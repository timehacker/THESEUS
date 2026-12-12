# THESEUS

**Modernize the system. Preserve its identity.**

Can a team replace a COBOL interest calculation without losing a rule that nobody documented? THESEUS explores that question using [AWS CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e), a public mainframe sample.

**Status — M1 technical feasibility complete.** The spikes verified a source-backed batch dependency, deterministic local COBOL replay and offline grading controls. The [spike reports](docs/spikes/README.md) describe the measured limits.

## The first demonstration

An architect asks whether an explicit zero interest rate triggers the default rate. An engineer follows the answer back to two COBOL branches, checks the behavior against the original program, then tests a Java replacement. A change that silently charges interest should block the rollout.

## Start here

| Goal | Read |
|---|---|
| Understand scope, users and approval decisions | [Product requirements](docs/product-requirements.md) |
| Trace a dependency across batch jobs | [Knowledge recovery](docs/knowledge-recovery.md) |
| Compare retrieval and agent strategies | [Evaluation design](docs/retrieval-evaluation.md) |
| Check technical feasibility | [Feasibility specifications and reports](docs/spikes/README.md) |
| Coordinate work across sessions | [Development workflow](docs/agentic-workflow.md) |

The legacy sample remains upstream. Use isolated copies of public or synthetic data. A local compatibility run cannot establish behavior on a production mainframe.
