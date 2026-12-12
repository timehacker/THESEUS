"""Join parser facts for the two jobs and verify the missing DD control."""

import csv
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from jclparser import parse_jcl


COPY = re.compile(r"""\s*COPY\s+['"]?([\w-]+)""", re.I)
TARGETS = ("CBTRN02C", "CBACT04C")
DATASET = "AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS"


def fixed_lines(path):
    return [
        " ".join(line[7:72].split()) if line[6:7] not in ("*", "/") else ""
        for line in path.read_text().splitlines()
    ]


def span(root, path, first, last=None):
    return [str(path.relative_to(root)), first, last if last is not None else first]


def original(root, path, anchor):
    lines = fixed_lines(path)
    candidates = [(path, lines)]
    copies = [(match[1].upper(), number) for number, line in enumerate(lines, 1)
              if (match := COPY.match(line))]
    for name, _ in copies:
        candidates.append((root / "app/cpy" / f"{name}.cpy", None))
    needle = anchor.split(" | ")
    matches = []
    for candidate, source in candidates:
        if source is None:
            source = fixed_lines(candidate)
        for index in range(len(source) - len(needle) + 1):
            if source[index:index + len(needle)] == needle:
                matches.append((candidate, index + 1))
    if len(matches) != 1:
        raise ValueError(f"{path.name}: {len(matches)} original matches for {anchor!r}")
    candidate, first = matches[0]
    location = span(root, candidate, first, first + len(needle) - 1)
    if candidate == path:
        return {"original": location}
    sites = [number for name, number in copies if name == candidate.stem]
    if len(sites) != 1:
        raise ValueError(f"Ambiguous COPY site for {candidate}")
    return {"original": location, "copy_site": span(root, path, sites[0])}


def selected(kind, operands):
    return (kind in {"program", "field", "compute"}
            or (kind, operands) in {
                ("assign", "TCATBAL-FILE:TCATBALF"),
                ("fd", "TCATBAL-FILE:FD-TRAN-CAT-BAL-RECORD"),
                ("read", "TCATBAL-FILE"),
                ("write", "FD-TRAN-CAT-BAL-RECORD"),
                ("rewrite", "FD-TRAN-CAT-BAL-RECORD"),
            })


def binding(root, member, program, assigns, broken=False):
    path = root / "app/jcl" / f"{member}.jcl"
    source = path.read_text()
    if broken:
        source, count = re.subn(r"(?m)^//TCATBALF DD[^\n]*\n// +DSN=[^\n]*\n", "", source)
        assert count == 1
    steps = [step for step in parse_jcl(source).steps if step.program == program]
    (step,) = steps
    (dd_name,) = assigns
    matches = [dd for dd in step.dd_statements if dd.name == dd_name]
    if not matches:
        return {"step": step.name, "dd": dd_name, "status": "unresolved_missing_dd"}
    (dd,) = matches
    dataset = dd.parameters["DSN"]
    lines = source.splitlines()
    assert lines[step.line_number - 1].startswith(f"//{step.name} EXEC PGM={program}")
    assert lines[dd.line_number - 1].startswith(f"//{dd_name} DD ")
    assert lines[dd.line_number].strip().endswith(f"DSN={dataset}")
    return {
        "step": step.name, "dd": dd.name, "dataset": dataset,
        "exec": span(root, path, step.line_number),
        "binding": span(root, path, dd.line_number, dd.line_number + 1),
    }


def dependency(writer, reader, write_binding, read_binding):
    dataset = write_binding.get("dataset")
    if dataset and dataset == read_binding.get("dataset"):
        return {"from": writer, "to": reader, "via": dataset, "direction": "write/read"}
    return None


def main():
    root, raw = map(Path, sys.argv[1:])
    revision = subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"], text=True).strip()
    assert revision == "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"
    facts = {program: [] for program in TARGETS}
    inventory = []
    with raw.open() as stream:
        for category, path, *values in csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
            if category == "fact":
                kind, operands, first, last, anchor = values
                if selected(kind, operands):
                    facts[Path(path).stem].append({
                        "kind": kind, "operands": operands, "expanded": [int(first), int(last)],
                        **original(root, root / path, anchor),
                    })
            else:
                assert category == "inventory"
                errors, cics, sql, sql_data, diagnostic = values
                status = "failed" if int(errors) else (
                    "partial" if any(map(int, (cics, sql, sql_data))) else "full"
                )
                item = dict(path=path, status=status, diagnostic=diagnostic,
                            embedded_text={"cics": int(cics), "sql": int(sql), "sql_data": int(sql_data)})
                if Path(path).stem in ("COACTUPC", "COTRTUPC"):
                    item["text_only_fallback"] = {
                        kind: [i for i, line in enumerate(fixed_lines(root / path), 1)
                               if re.match(rf"EXEC {kind}\b", line)]
                        for kind in ("CICS", "SQL")
                    }
                inventory.append(item)
    assert len(inventory) == len({entry["path"] for entry in inventory}) == 44

    def operands(program, kind):
        return {f["operands"] for f in facts[program] if f["kind"] == kind}

    def assigns(program):
        return {pair.split(":")[1] for pair in operands(program, "assign")
                if pair.split(":")[0] == "TCATBAL-FILE"}

    posting, interest = TARGETS
    for program in TARGETS:
        assert operands(program, "program") == {program}
        (field,) = [f for f in facts[program] if f["kind"] == "field"]
        assert field["original"] == ["app/cpy/CVTRA01Y.cpy", 9, 9]
        assert field["copy_site"] == [f"app/cbl/{program}.cbl",
                                      126 if program == posting else 97,
                                      126 if program == posting else 97]
    assert operands(posting, "fd") == {"TCATBAL-FILE:FD-TRAN-CAT-BAL-RECORD"}
    assert operands(posting, "write") == operands(posting, "rewrite") == {"FD-TRAN-CAT-BAL-RECORD"}
    assert operands(interest, "read") == {"TCATBAL-FILE"}
    assert operands(interest, "compute") == {"TRAN-CAT-BAL"}

    post = binding(root, "POSTTRAN", posting, assigns(posting))
    calc = binding(root, "INTCALC", interest, assigns(interest))
    missing = binding(root, "INTCALC", interest, assigns(interest), broken=True)
    edge = dependency(posting, interest, post, calc)
    broken_edge = dependency(posting, interest, post, missing)
    assert edge == {"from": posting, "to": interest, "via": DATASET, "direction": "write/read"}
    assert broken_edge is None
    assert "dataset" not in missing and missing["status"] == "unresolved_missing_dd"
    print(json.dumps(dict(
        revision=revision, artifacts=facts, jcl=[post, calc],
        edge=edge, broken_control={"binding": missing, "edge": broken_edge},
        inventory_counts=dict(Counter(i["status"] for i in inventory)), inventory=inventory,
    ), indent=2))


if __name__ == "__main__":
    main()
