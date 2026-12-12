"""Run the unmodified batches in isolated fixtures and check replay outcomes."""

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SOURCE_REV = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"
HARNESS_REV = "0cdf1ab52ab1bfb3a6a270621f913cbb4655fa05"
SAMPLE_FILES = ("dailytran.txt", "cardxref.txt", "acctdata.txt", "tcatbal.txt", "discgrp.txt")
TX_AMOUNT = slice(132, 143)
POSITIVE = b"{ABCDEFGHI"
NEGATIVE = b"}JKLMNOPQR"


def records(path, size):
    rows = path.read_bytes().splitlines()
    assert all(len(row) == size for row in rows), path
    return rows


def write_records(path, rows):
    path.write_bytes(b"".join(row + b"\n" for row in rows))


def cents(value):
    digit = value[-1]
    if digit in POSITIVE:
        return int(value[:-1]) * 10 + POSITIVE.index(digit)
    if digit in NEGATIVE:
        return -(int(value[:-1]) * 10 + NEGATIVE.index(digit))
    return int(value)


def revision(path):
    return subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True).strip()


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def differences(left, right):
    names = {path.name for folder in (left, right) for path in folder.iterdir()}
    return [name for name in sorted(names)
            if not (left / name).is_file() or not (right / name).is_file()
            or (left / name).read_bytes() != (right / name).read_bytes()]


def transaction_amounts(path):
    rows = records(path, 350)
    amounts = {row[:16]: cents(row[TX_AMOUNT]) for row in rows}
    assert len(amounts) == len(rows), path
    return amounts


def run(env, harness, program, output, inputs=None, expected=0):
    if inputs:
        env = {**env, "INPUT_DIR": str(inputs)}
    result = subprocess.run(
        ["bash", harness, program, output], env=env, capture_output=True, text=True,
    )
    output.mkdir(exist_ok=True)
    (output.parent / f"{output.name}.stderr").write_text(result.stderr)
    assert result.returncode == expected, result.stderr
    return int((output / "RC.txt").read_text())


def rate_fixtures(work, post, sample):
    """Keep a positive first balance and add a zero-rate second account to flush it."""
    first, second = b"00000000001", b"00000000002"
    category = b"010001"
    group, sentinel, default = b"THS-S2TEST", b"THS-S2SENT", b"DEFAULT   "
    balances = {row[:17]: row for row in records(post / "TCATBALF.txt", 50)}
    balance_rows = [balances[account + category] for account in (first, second)]
    assert all(cents(row[17:28]) > 0 for row in balance_rows)
    account_rows = [
        row[:112] + ({first: group, second: sentinel}.get(row[:11], row[112:122])) + row[122:]
        for row in records(post / "ACCTFILE.txt", 300)
    ]
    (default_row,) = [row for row in records(sample / "discgrp.txt", 50)
                      if row[:16] == default + category]
    default_rate = cents(default_row[16:22])
    assert default_rate == 1500
    zero = b"00000{" + b"0" * 28
    for name in ("explicit-zero", "specific-missing", "default-missing"):
        fixture = work / f"input-{name}"
        fixture.mkdir()
        write_records(fixture / "ACCTFILE.txt", account_rows)
        write_records(fixture / "TCATBALF.txt", balance_rows)
        rate_rows = [sentinel + category + zero]
        if name != "default-missing":
            rate_rows.append(default_row)
        if name == "explicit-zero":
            rate_rows.append(group + category + zero)
        write_records(fixture / "DISCGRP.txt", rate_rows)
        for path in sorted(fixture.iterdir()):
            print(f"fixture {name} {path.name} {hash_file(path)}")
    account_before = cents(account_rows[0][12:24])
    return first, account_before, cents(balance_rows[0][17:28]), default_rate


def main():
    source, compat, scratch = (Path(arg).resolve() for arg in sys.argv[1:])
    assert revision(source) == SOURCE_REV and revision(compat) == HARNESS_REV
    assert not subprocess.check_output(["git", "-C", source, "status", "--porcelain", "--", "app"])
    assert not subprocess.check_output(["git", "-C", compat, "status", "--porcelain", "--", "legacy"])
    sample = source / "app/data/ASCII"
    work = Path(tempfile.mkdtemp(prefix="replay-", dir=scratch))
    print(f"work {work}", flush=True)
    for name in SAMPLE_FILES:
        print(f"input {name} {hash_file(sample / name)}")

    harness_dir = work / "harness"
    shutil.copytree(compat / "legacy/harness", harness_dir)
    harness = harness_dir / "run.sh"
    info = subprocess.check_output(["cobc", "-info"], text=True)
    module_ext = re.search(r"(?m)^COB_MODULE_EXT\s*:\s*(\w+)$", info)[1]
    if module_ext != "so":
        body = harness.read_text()
        assert body.count('.so"') == 2
        harness.write_text(body.replace('.so"', f'.{module_ext}"'))

    env = dict(PATH=os.environ["PATH"], LC_ALL="C", CARDDEMO_HOME=str(source),
               CARDDEMO_CURRENT_DATE="2022071800000000", TMPDIR=str(work))
    for index in (1, 2):
        post, interest = work / f"post-{index}", work / f"interest-{index}"
        assert run(env, harness, "CBTRN02C", post) == 4
        assert run(env, harness, "CBACT04C", interest, post) == 0

    post, interest = work / "post-1", work / "interest-1"
    for baseline, other in (
        (post, work / "post-2"), (interest, work / "interest-2"),
        (post, compat / "legacy/golden/CBTRN02C"),
        (interest, compat / "legacy/golden/CBACT04C-after-CBTRN02C"),
    ):
        delta = differences(baseline, other)
        assert not delta, (baseline, other, delta)
        print(f"byte equality {baseline.name} {other.name} ({len(list(baseline.iterdir()))} files)")

    posted = transaction_amounts(post / "TRANFILE.txt")
    interest_amounts = transaction_amounts(interest / "TRANSACT.txt")
    print(f"posted {len(posted)} ({sum(value != 0 for value in posted.values())} nonzero)")
    print(f"interest {len(interest_amounts)} ({sum(value != 0 for value in interest_amounts.values())} nonzero)")
    assert len(posted) == 262 and any(posted.values())
    assert len(interest_amounts) == 50 and any(interest_amounts.values())
    assert len(records(post / "DALYREJS.txt", 430)) == 38
    assert len(records(post / "TCATBALF.txt", 50)) == 100
    accounts_before = records(post / "ACCTFILE.txt", 300)
    accounts_after = records(interest / "ACCTFILE.txt", 300)
    changes = [before[:11] for before, after in zip(accounts_before, accounts_after, strict=True)
               if before != after]
    assert len(changes) == 49
    last = accounts_after[-1]
    last_tx = records(interest / "TRANSACT.txt", 350)[-1]
    assert last == accounts_before[-1] and last[:11] == b"00000000050"
    assert last_tx[45:56] == last[:11] and cents(last_tx[TX_AMOUNT]) == 1877
    print(f"accounts changed {len(changes)}, last account balance {cents(last[12:24])}, "
          f"last interest {cents(last_tx[TX_AMOUNT])} (cents)")

    mutation = work / "mutated-interest"
    shutil.copytree(interest, mutation)
    tx_path = mutation / "TRANSACT.txt"
    rows = records(tx_path, 350)
    first = rows[0]
    original_amount = cents(first[TX_AMOUNT])
    sign = first[142]
    assert sign in POSITIVE and sign != POSITIVE[-1]
    rows[0] = first[:142] + bytes([POSITIVE[POSITIVE.index(sign) + 1]]) + first[143:]
    write_records(tx_path, rows)
    assert differences(interest, mutation) == ["TRANSACT.txt"]
    changed = transaction_amounts(tx_path)
    assert [key for key in interest_amounts if interest_amounts[key] != changed[key]] == [first[:16]]
    assert changed[first[:16]] == original_amount + 1
    print(f"mutation {first[:16].decode()} {original_amount} -> {changed[first[:16]]} cents")

    account, before, balance, default_rate = rate_fixtures(work, post, sample)
    expected_interest = balance * default_rate // 120000
    assert expected_interest > 0
    for case, expected_status in (("explicit-zero", 0), ("specific-missing", 0), ("default-missing", 16)):
        output = work / case
        rc = run(env, harness, "CBACT04C", output, work / f"input-{case}", expected_status)
        assert rc == expected_status
        log = (output / "SYSOUT.txt").read_text()
        assert log.count("TRY WITH DEFAULT GROUP CODE") == int(case != "explicit-zero")
        if case == "default-missing":
            assert "ERROR READING DEFAULT DISCLOSURE GROUP" in log
            stderr = (work / f"{case}.stderr").read_text()
            assert "CEE3ABD: ABEND U0999" in stderr + log
            assert not (output / "TRANSACT.txt").exists()
            print(f"{case} balance {balance} cents, RC={rc}, ABEND U0999, output export skipped")
            continue
        rows = records(output / "TRANSACT.txt", 350)
        amounts = [cents(row[TX_AMOUNT]) for row in rows]
        expected_amounts = [] if case == "explicit-zero" else [expected_interest]
        assert amounts == expected_amounts and all(row[45:56] == account for row in rows)
        (after,) = [row for row in records(output / "ACCTFILE.txt", 300) if row[:11] == account]
        assert cents(after[12:24]) == before + sum(expected_amounts)
        print(f"{case} balance {balance} cents, RC={rc}, tx cents={amounts}, "
              f"account cents {before} -> {cents(after[12:24])}")


if __name__ == "__main__":
    main()
