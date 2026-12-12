"""Verify individual Promptfoo assertions, including deliberate failures."""

import json
import sys
from pathlib import Path


EXPECTED_FAILURES = {1: set(), 2: {"completeness"}, 3: {"validity"}, 4: {"behavior"}}


def main():
    result = json.loads(Path(sys.argv[1]).read_text())["results"]
    stats = result["stats"]
    assert (stats["successes"], stats["failures"], stats["errors"]) == (1, 3, 0), stats
    observed = {}
    for row in result["results"]:
        fixture = row["vars"]["fixture"]
        assert fixture not in observed
        response = row["response"]
        assert response["cached"] is False
        audit = response["metadata"]["input_audit"]
        assert audit["application"] == {
            "question": "Does an explicit zero interest rate trigger the default lookup?",
            "fixture": fixture,
        }
        assert audit["variable_keys"] == ["__evalId", "__evalStepId", "__repeatIndex", "fixture"]
        assert audit["test_keys"] == ["assert", "metadata", "options", "vars"]
        assert audit["framework_keys"] == [
            "bustCache", "evaluationId", "prompt", "repeatIndex", "test", "testIdx", "vars",
        ]
        checks = row["gradingResult"]["componentResults"]
        assert len(checks) == 3 and {check["reason"] for check in checks} == {
            "behavior", "completeness", "validity",
        }
        failed = {check["reason"] for check in checks if not check["pass"]}
        assert row["success"] == (not failed)
        observed[fixture] = failed
        print(f"fixture {fixture}: " + ", ".join(
            f"{check['reason']}={'pass' if check['pass'] else 'fail'}" for check in checks
        ))
    assert observed == EXPECTED_FAILURES, observed
    print("All verdicts and application input audits matched.")


if __name__ == "__main__":
    main()
