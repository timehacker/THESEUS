# Knowledge recovery

[Product scope](product-requirements.md) · Proposed responsibilities and acceptance checks

## Five bounded contexts

| Context | Owns | Provides |
|---|---|---|
| Discovery | Inventory, parsed facts, investigation traces and candidate interpretations | Findings with revision and source locations |
| Knowledge Management | Versioned concepts, capabilities, rules, review state and evidence links | Knowledge snapshots and open questions |
| Transformation | Boundary comparisons, contracts, plans and patches | A candidate build and contract version |
| Verification | Independent fixtures, runs, differences and coverage gaps | A report bound to source, contract and build |
| Migration | Traffic policy, approvals and batch decisions | Authoritative result selection and rollback history |

Start with a modular monolith. Each producer retains its evidence. Knowledge Management links to it. Agents may propose interpretations. Static facts, approvals and execution results retain independent provenance.

## Recover capabilities from the bottom up

1. Parse programs, paragraphs, COPY references, file access, JCL steps and dataset bindings at a fixed revision. Preserve each step from logical file to physical dataset. Record dynamic and unresolved references.
2. Extract local facts and potential rules from paragraphs, main logic, copybook fields and job steps. Aggregate by program, then follow control and data dependencies into cross-program processes and capabilities. Preserve orphaned findings, aliases and contradictions.
3. Link higher-level claims to the original text. Keep runtime samples separate with build, input and output identifiers. Generate the graph and Markdown from the same snapshot.
4. Retrieve existing evidence before investigating a question. Propose revisions when a gap is resolved. Keep older knowledge snapshots available to existing contracts and reports.
5. Include snapshot IDs in queries. Rebuild stale projections or query authoritative records directly. Approval checks always read authoritative versions.

## Worked example: how does posting affect interest?

Static observations from [CardDemo 59cc6c2](https://github.com/aws-samples/aws-mainframe-modernization-carddemo/tree/59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e/app).

| Location | Evidence |
|---|---|
| POSTTRAN.jcl 23, 42 and INTCALC.jcl 22, 28 | The two jobs execute CBTRN02C and CBACT04C and bind the same TCATBALF dataset |
| CBTRN02C.cbl 503–528 | Posting accumulates transaction amounts and writes or rewrites the category balance |
| CBACT04C.cbl 326, 462–469 | Interest processing reads the balance and uses it with the rate |
| CBTRN02C.cbl 126 and CBACT04C.cbl 97 | Both reference CVTRA01Y. A shared layout alone cannot establish data direction |

The source supports a data dependency. Confirm actual job order, reruns and snapshot timing separately from scheduler configuration or execution records.

## Review rubric

| Level | Question |
|---|---|
| L1 Program summary | Does the summary describe purpose, inputs, outputs and external writes? |
| L2 Rules | Does it distinguish zero from missing and cite both branches? |
| L3 Processes | Can it follow posting to interest with the correct read and write direction? |
| L4 Domain model | Can a reviewer trace a business concept to implementation and a changed field back to affected capabilities and unknowns? |
| L5 Candidate boundaries | How does a calculator alone compare with the Interest Decision Service on input completeness, ownership, side effects and verification cost? |
| L6 Initial roadmap | Which evidence is required before shadow comparison and staged adoption? Which business or ownership decisions remain open? |

Report file processing on the full inventory. Sample posting, interest, an online transaction and an extension for independent semantic review. Label the sample before viewing generated answers. Allow synonyms and defensible alternative groupings. Report citation validity, support, labeled rule recall, direction accuracy, omitted exceptions and fabricated dependencies separately.
