# Retrieval and evaluation design

Experiments are planned. [Product decisions](product-requirements.md) define the scope.

## Keep evidence independent

- **Offline discovery** — report coverage per program, missed rules, false merges and broken references. Grade local extraction and aggregation separately against independent labels. Do not credit offline discovery for facts recovered only during a later investigation.
- **Online questions** — freeze the knowledge snapshot. Track whether evidence came from that snapshot or direct source inspection. Separate static findings, model interpretations and execution samples.
- **Runtime** — reference original COBOL runs. Distinguish unexecuted, unobservable and divergent behavior.
- **Candidate selection** — supply the pinned application and a neutral objective. Exclude project docs, task descriptions, prior conversations and hidden labels from the index and model inputs. Seal the top three recommendations and supporting evidence before revealing the reference task. Evaluate other plausible boundaries on their merits.

## Retrieval experiments

| Variant | Change | What to inspect |
|---|---|---|
| R0 | Fixed chunks and BM25 | Baseline |
| R1 | Structural chunks | Lost branch conditions or callers |
| R2 | Add embeddings and reciprocal rank fusion | Business vocabulary versus technical identifiers |
| R3 | Expand along typed, directed edges | Multi-file coverage and irrelevant context |
| R4 optional | Rerank the same R3 candidate pool | Gains within a fixed context budget versus added cost |

Hold questions, revision, model, template, answer format and final context budget fixed. Match evidence by original source spans across chunkers. Report recall, complete evidence rate, unsupported claims, latency and cost with counts per question type. A complete hit includes every required span in at least one accepted evidence set. Compare candidates retrieved with context actually delivered.

If evidence is missing from candidates, inspect parsing, recall and graph edges. If retrieved evidence disappears during packing, test ranking and budget changes. If the model sees all evidence but answers incorrectly, repeat with hand-selected evidence and inspect interpretation, ambiguity and grading.

## Investigation and agent comparison

Compare single-pass retrieval, a tool loop, then a loop with evidence checks. Start with the explicit OpenAI SDK implementation. Use identical tools, model, questions, budgets and graders for the Agents SDK comparison. Change one major variable at a time.

Load question and snapshot → choose read-only tool → validate arguments and budget → search, read source, follow dependencies or inspect observations → update evidence and gaps → continue, answer or stop. Distinguish sufficient evidence, no progress, tool failure and budget exhaustion. Return partial answers with explicit unknowns.

Log run and snapshot IDs, model and prompt versions, tools, sanitized arguments, result references, ranks, evidence changes, checks, latency, usage, cost and stop reason. Preserve sanitized tool responses for replay. Use independent annotations to judge semantic support. Source coordinates alone cannot prove a claim.

## Grading integration

Use a [Promptfoo Python provider](https://www.promptfoo.dev/docs/providers/python/) and [Python assertions](https://www.promptfoo.dev/docs/configuration/expected-outputs/python/). Pass only allowlisted questions and configuration to the application. Grade against separate expected spans. See [S3](spikes/README.md#s3--evidence-grading) for fault controls.

## Transformation comparison

Compare direct Codex, Codex with reviewed contracts, then contracts plus bounded development feedback. Use matching tasks, model and budgets. Keep final acceptance data outside the repair loop. Record task count, repetitions, differences, repairs, elapsed time and cost. Many test inputs for one transformation still represent one migration task.
