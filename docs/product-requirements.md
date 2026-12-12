# THESEUS | Product requirements v0.7

13 December 2026 · Design baseline · Implementation pending

## Customer problem

A fictional card issuer wants to change its interest policies. Its engineers cannot confidently explain which historical exceptions still apply. A modernization architect needs to find affected jobs and data. A software engineer needs to catch a change in behavior before switching traffic. Both need the same evidence, viewed from opposite directions.

The product aims to reduce lost knowledge, migration risk and time to change a rule. Local experiments measure technical outcomes. Actual customer savings and adoption remain hypotheses.

## Scope and priorities

The 1–2 week MVP targets [CardDemo revision 59cc6c2](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app). Recover knowledge across the entire application and validate a single COBOL-to-Java slice, the **Interest Decision Service**. Preserve the source revision and follow each rule through its contract, tests, implementation, verification run and migration decision in both directions.

Prioritize discovery depth, a complete observable agent loop and reproducible evaluations. Preserve one transformation, a differential test and a basic Strangler Fig demonstration. Defer elaborate rollout controls, general transpilation, full CICS or z/OS deployment, database migration, production identity and real financial writes.

## User journey and acceptance

| Stage | User action | Observable outcome |
|---|---|---|
| Discover | Import a revision, inspect capabilities and ask follow-up questions | Inventory, dependencies, rules, conditions, exceptions, unknowns and original source links |
| Plan | Compare extraction boundaries | Ranked candidates with side effects, missing information and reasons to defer |
| Transform | Approve a boundary or import a reviewed contract independently | Reviewable patch, characterization tests and independently runnable Java service |
| Verify | Compare matched inputs | Replayable matches, differences, environment failures and untested cases |
| Migrate | Review shadow data and approve a staged rollout | One authoritative result per decision, rollout history and rollback evidence |

Discovery can run alone. Follow-up investigations submit proposed changes to the knowledge baseline. Preserve reviewed versions when new findings conflict.

## Coverage and technical decisions

- Inventory all 240 files under app/ including extensions. The initial count includes 44 COBOL, 62 copybook, 46 JCL and 21 BMS files. Record parsed, partial, unsupported, failed and non-source assets. Account for every COBOL program, including programs with no recovered rules. Treat scripts and diagrams as supplemental evidence.
- Combine bottom-up static analysis, model interpretation and runtime observations. Target L1–L4 across the application, selected L5 boundaries and limited L6 recommendations. See [knowledge recovery](knowledge-recovery.md).
- Use five bounded contexts. Relational data owns state. Derive graph projections and Markdown from structured, versioned knowledge. Express contracts as JSON or YAML to generate tests and validate inputs and outputs.
- Use a Java CLI around ProLeap to emit language-neutral intermediate records for Python. Validate JCL separately. Use PostgreSQL, pgvector, BM25S and NetworkX. Validate tools before relying on them.
- Share the Python workflow between the CLI and React/TypeScript workbench. Reserve an MCP integration point. Build discovery with an explicit OpenAI SDK loop. Compare the Agents SDK later under equal conditions. Codex handles bounded code changes.
- Evaluate offline knowledge and online investigation separately with Promptfoo. Prioritize structural chunking, hybrid retrieval and graph expansion. Trial reranking only for demonstrated ranking losses. See [evaluation design](retrieval-evaluation.md) and [development workflow](agentic-workflow.md).

## Acceptance story

An architect asks whether a zero rate triggers fallback. Cite both [record status handling](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT04C.cbl#L415-L460) and the [zero-rate branch](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT04C.cbl#L210-L217). Keep source support, observed behavior and business approval separate.

An engineer introduces a defect that treats zero as missing. Hold a positive balance and nonzero default rate constant. Compare an explicit zero record with a missing record. Compare transaction creation, amounts and batch status. Trace a mismatch to the inputs, builds, patch, rule, source and approvals. Show gaps where checks have never run.

## Proposed approval points

1. Before transformation, the architect reviews the boundary, contract, allowed changes and unresolved risks. Validate the same information for an imported contract.
2. Before the first authoritative Java decision, the migration owner reviews differential results, shadow evidence and rollout policy. Block promotion if critical differences or missing evidence remain.

Record approver, time, scope and versions locally. Contract changes reopen affected approvals. Implementation changes require fresh verification and rollout approval. Keep historical evidence.

## Reference boundary and rollout

The [original batch program](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app/cbl/CBACT04C.cbl#L415-L500) reads records, calculates interest and writes transactions. The adapter supplies balance, account group, transaction category, candidate rate snapshots and lookup statuses. Java selects the rate and returns a decision, amount or failure. The legacy side retains writes.

| Input | Behavior to verify |
|---|---|
| Specific rate found and nonzero | Use that rate and compare monetary precision |
| Specific rate zero, default nonzero | Skip interest without fallback |
| Specific record missing | Look up the default group for the same category |
| Default also missing | Preserve batch failure semantics |
| Other read failure | Distinguish from a missing record |
| Zero, negative, fractional or boundary balance | Establish behavior using the original and flag unreachable inputs |

Run unchanged COBOL on isolated file copies. Align results by account and input record. Mark inferred events separately. GnuCOBOL evidence applies only to the tested environment. A rewritten simulator cannot establish the original baseline.

Use stable account cohorts, shadow comparison, canary and progressive adoption. A critical mismatch stops promotion and restores legacy authority. Preserve required batch failure. Routing rollback cannot undo committed writes. If only batch replay works, label record-level routing unverified.
