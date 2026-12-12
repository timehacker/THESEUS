# Development workflow

Use Codex for planning and execution, Beads for local task state and selected Matt Pocock skills for engineering practices. The Discovery Agent under development has a separate context and permission model.

## Session handoffs

| Session | Responsibility | Handoff |
|---|---|---|
| Architecture | Maintain scope, trade-offs and milestone boundaries | A decision, alternatives and measurable acceptance criteria |
| Implementation | Claim scoped work, build the smallest observable slice and run checks | Patch, reproduction commands and limitations |
| Evaluation | Maintain independent labels and compare runs | Per-case failures, metrics and versioned inputs |
| Review | Inspect a clean diff against the spec, challenge provenance and test quality | Findings with file locations and remaining risk |

Use the repository as shared memory. Keep work status in Beads, long-lived choices in decision records and measurements in reports. A temporary Codex plan covers one slice. Use a fresh review context rather than relying on implementation history.

## Milestones

1. **Feasibility** — [S1, S2 and S3](spikes/README.md). Establish parser fidelity, COBOL replay limits and grading sensitivity. Resolve each hypothesis with evidence, including negative results.
2. **Evaluation** — freeze a reviewed development set and separate acceptance cases. Measure a simple retrieval baseline. Build an execution baseline only after successful replay.
3. **Architecture and implementation** — use the spike findings to settle the IR, data model and interfaces. Trace a question to source with an explicit loop. Compare retrieval variants before changing agent frameworks.
4. **Workbench** — share query and review operations between CLI and web. Follow a rule to source and a mismatch back to a rule.
5. **Delivery** — package the demonstration, reports, reproduction instructions and known limitations. Save evidence throughout development.

## Working agreement

The owner selects a milestone once. The implementation session claims ready tasks within that milestone without requesting permission for each issue. Keep one Beads writer for the embedded database. When work is blocked, record the cause and continue other eligible tasks. Pause for scope changes, required external access or decisions that alter acceptance criteria.

Use a failing test for deterministic behavior and a fixed dataset with a scoring rule for model behavior. Reviews should check source mapping, stale versions, leakage, weakened tests and unhandled failures. Each handoff should identify one decision, a rejected alternative, a failure example and the evidence behind the recommendation.

## Session starters

- **Implementation** — Read AGENTS.md and docs/spikes/README.md. For the approved milestone, inspect ready issues, start with S1 if available and work through independent tasks. Keep reports reproducible.
- **Evaluation** — Read docs/retrieval-evaluation.md. Review the S3 control cases and propose independent labels without exposing them to the application.
- **Review** — Compare the specific patch and evidence to its spike criteria in a fresh context. Reproduce the negative control and report discrepancies before suggesting changes.
