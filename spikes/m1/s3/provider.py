"""Deterministic output fixtures behind an allowlisted Promptfoo adapter."""

import json
from pathlib import Path


QUESTION = "Does an explicit zero interest rate trigger the default lookup?"
SOURCE = "app/cbl/CBACT04C.cbl"
CORRECT = (
    "A missing specific rate record triggers the default lookup. "
    "A successful lookup with a zero rate skips interest without looking up the default."
)


def fixed_response(question, fixture):
    assert question == QUESTION and type(fixture) is int and 1 <= fixture <= 4
    fallback = [SOURCE, 415, 460]
    zero_branch = [SOURCE, 210, 217]
    citations = [fallback] if fixture == 2 else [fallback, zero_branch]
    if fixture == 3:
        citations.append([SOURCE, 99999, 100000])
    explanation = CORRECT
    if fixture == 4:
        explanation = "A missing rate and an explicit zero rate both trigger the default lookup."
    return json.dumps({"explanation": explanation, "citations": citations})


def call_api(prompt, options, context):
    """Accept only the pinned framework envelope and forward two application inputs."""
    fixture = context["vars"]["fixture"]
    eval_id = context["evaluationId"]
    assert isinstance(eval_id, str) and eval_id.startswith("eval-")
    assert options == {"config": {"basePath": str(Path(__file__).resolve().parent)}, "env": {}}
    assert context == {
        "vars": {
            "fixture": fixture,
            "__evalId": eval_id,
            "__evalStepId": f"test-{fixture - 1}-prompt-0-repeat-0",
            "__repeatIndex": 0,
        },
        "prompt": {
            "raw": QUESTION, "label": QUESTION, "template": QUESTION,
            "config": {"disableConversationVar": True},
        },
        "test": {
            "vars": {"fixture": fixture},
            "assert": [
                {"type": "python", "value": f"file://grader.py:{check}"}
                for check in ("behavior", "completeness", "validity")
            ],
            "options": {"disableConversationVar": True},
            "metadata": {},
        },
        "repeatIndex": 0,
        "testIdx": fixture - 1,
        "bustCache": True,
        "evaluationId": eval_id,
    }, "Unexpected fields or values in Promptfoo provider context"
    return {
        "output": fixed_response(prompt, fixture),
        "metadata": {
            "input_audit": {
                "application": {"question": prompt, "fixture": fixture},
                "framework_keys": sorted(context),
                "variable_keys": sorted(context["vars"]),
                "test_keys": sorted(context["test"]),
            },
        },
    }
