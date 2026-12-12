# M1 | Feasibility spikes

**Status — complete.** See [S1 source provenance](S1.md), [S2 COBOL replay](S2.md) and [S3 evidence grading](S3.md) for commands, results and limits. These are independent investigations. Start with S1 when reproducing the milestone.

Use the [fixed CardDemo revision](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e). Keep original inputs read-only. Use temporary copies for mutations. No model calls, production systems or application database are needed.

## S1 — Source provenance

**Question.** Can [ProLeap](https://github.com/uwol/proleap-cobol-parser) and a [JCL parser](https://pypi.org/project/jcl-parser/) recover a cross-program dependency without losing source coordinates?

1. Start with CBTRN02C, CBACT04C, their copybooks and the POSTTRAN and INTCALC jobs. Use a batch Java CLI for COBOL and emit minimal artifact, symbol, relationship and location records.
2. Trace transaction posting to interest through TCATBALF. Compare with the [hand-checked locations](../knowledge-recovery.md). Verify at least one COPY expansion maps to the original definition and use site.
3. Remove one DD binding in a temporary fixture. The system must flag the unresolved physical edge. Shared copybook usage alone is insufficient.
4. Probe COACTUPC and COTRTUPC for large programs and embedded CICS or SQL. Report text-only handling explicitly. If feasible, report full, partial and failed parses across 44 programs.

**Exit evidence.** Commands, versions, example output with original spans, broken-binding result and a recommendation on parser suitability. Separate native parser facts from adapter inferences.

## S2 — COBOL replay

**Question.** Can unchanged batch programs produce a trustworthy local reference?

1. Run POSTTRAN then INTCALC against disposable copies. Check the [public compatibility notes](https://github.com/V2-Digital/aisdlc-carddemo/blob/main/legacy/README.md) and reproduce findings independently.
2. Record compiler version, flags, file bindings, input hashes, time handling and signed numeric encoding. Require a nonzero transaction and a second run from identical starting data.
3. Compare transactions, balances and batch status. Document each normalization. Check zero rate, missing rate and missing default where feasible. Preserve any unexplained difference.
4. As a negative control, change one output amount in a disposable copy and verify the comparator detects it.

**Exit evidence.** Commands, matched records, repeatability report, failed control or detected difference, and whether record-level routing is supportable. Distinguish compiler compatibility from mainframe parity.

## S3 — Evidence grading

**Question.** Does Promptfoo detect an incomplete explanation even if the cited line exists?

Use a deterministic Python provider for the question “Does an explicit zero interest rate trigger the default lookup?” Require both CBACT04C.cbl 415–460 and 210–217. The expected explanation distinguishes a missing record from a successful lookup with a zero rate.

| Fixed response | Expected verdict |
|---|---|
| Correct explanation and both spans | Pass |
| Correct explanation, only the fallback span | Fail completeness |
| Correct explanation, nonexistent location | Fail citation validity |
| Incorrect explanation, both spans | Fail the labeled behavior check |

**Exit evidence.** Reproduction command, pinned versions and observed verdicts for all four controls. Keep answers in the grader. Confirm the provider only receives permitted input fields. A labeled fixture does not establish general semantic accuracy.

## Report format

Save each result alongside this file as S1.md, S2.md or S3.md. Include the hypothesis, revision, environment, exact commands, expected versus observed outcomes, negative control, limitations, decision and next dependency. Link the report from the issue.
