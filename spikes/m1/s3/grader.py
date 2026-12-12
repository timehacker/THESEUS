"""Independent labels and checks for the four fixed-response controls."""

import json
import os
import subprocess


REVISION = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"
SOURCE_PATH = "app/cbl/CBACT04C.cbl"
REQUIRED = {(SOURCE_PATH, 415, 460), (SOURCE_PATH, 210, 217)}
EXPECTED_EXPLANATION = (
    "A missing specific rate record triggers the default lookup. "
    "A successful lookup with a zero rate skips interest without looking up the default."
)


def grade(name, passed):
    return {"pass": passed, "score": int(passed), "reason": name}


def behavior(output, context):
    return grade("behavior", json.loads(output)["explanation"] == EXPECTED_EXPLANATION)


def completeness(output, context):
    provided = {tuple(span) for span in json.loads(output)["citations"]}
    return grade("completeness", REQUIRED <= provided)


def validity(output, context):
    raw = subprocess.check_output([
        "git", "-C", os.environ["S3_CARDDEMO"], "show", f"{REVISION}:{SOURCE_PATH}",
    ])
    line_count = len(raw.splitlines())
    citations = json.loads(output)["citations"]
    valid = bool(citations) and all(
        path == SOURCE_PATH and type(start) is int and type(end) is int
        and 1 <= start <= end <= line_count for path, start, end in citations
    )
    return grade("validity", valid)
