# Goal 01 · Reference design for relational discovery

**Review status** Proposed Stage 01 design for approval. Canonical baseline `b6699a807804c0e18c5ccb31bc9c37ac7f09017e`. The experiment asks whether learning local, reusable conditions improves forecasts on new entities in a synthetic world with the same hidden dynamics. The unit of scientific replication is an independently drawn rule world.

## Authority and audit

We reviewed [agent constraints](../../AGENTS.md), the [overview](../../README.md) and all eight canonical documents at the baseline. [Traceability](TRACEABILITY.md) indexes each source, including requirements deliberately assigned to later stages. The [decision log](../../evidence/goal-01/DECISION_LOG.md) records the interpretation of open terms. Scope follows the Stage 01 gate in the [roadmap](../../docs/ROADMAP.md).

| ID | Normative requirement for the proposed E01 profile | Observable acceptance condition |
| --- | --- | --- |
| R01 | Preserve entity equality and directed relation semantics across real edits within an episode. | AC1 checks graph validity, round trips and identity renaming. |
| R02 | Use variable-bound ARTs, learned numerical parameters and bounded event-local activation. | AC2 checks enumeration and probability conservation against hand fixtures and a scan. |
| R03 | Commit a normalized forecast before learning the actual edit. Distinguish abstention mass, an observed empty edit and invalid input. | AC2 and AC3 check concrete scores, ordering and isolation. |
| R04 | Attribute parameter evidence and generate structural proposals only from actual training data. | AC4 checks fractional credit, lineage, prospective selection and rollback. |
| R05 | Give every method equivalent observations, feedback permissions and ceilings. Measure the entire computation. | AC5 pairs streams, reconciles all physical jobs and gates confirmation on the signed global budget. |
| R06 | Test H01 independently on previously unseen identities. Report frozen and adaptive results separately. | AC6 fixes five primary comparisons including grammar-matched B4 and reports structural attribution separately from superiority. |
| R07 | Preserve replayable artifacts and protect the fixed kernel. | AC3, AC5 and AC7 require isolation, deterministic restart, hashed archives and independently reproducible comparison charts. |

## Design decisions to review

The theory leaves grounding, scheduling, overlap, novelty, search and selection open. For E01 we propose fully observed small graphs, two ordered event roles, a five-edit alphabet, one-step activation, a mixture with fractional credit and prospective single-proposal admission. A passive evaluator supplies stimuli. The split between observed graph updates and learning is essential even when knowledge is frozen. The owner approved CPython 3.14 for the initial reference implementation. Each design choice can be rejected in review without altering Theory v1.0.

## Reading and execution order

1. [Mathematical reference](MATHEMATICAL_REFERENCE.md) specifies prediction and state evolution.
2. [Technology decision](TECHNOLOGY_DECISION.md) compares four implementation paths.
3. [Architecture](ARCHITECTURE.md) specifies ownership, messages, telemetry and five proposed diagrams.
4. [E01 protocol](E01_PROTOCOL.md) defines the generator, splits, comparators and scientific decision rule.
5. [Implementation plan](IMPLEMENTATION_PLAN.md) defines engineering acceptance AC1–AC7. [Tasks](TASKS.md) identifies dependencies and executable test obligations.

**Status of claims.** Definitions establish what a conforming implementation computes. Algorithms and numeric settings are proposals. H01 is a falsifiable prediction. The [validation report](../../evidence/goal-01/VALIDATION_REPORT.md) records checks on this specification. Scientific support requires later observations. H02–H06 have separate gates. Hardware, license and wider runtime choices remain open as recorded in the [decision log](../../evidence/goal-01/DECISION_LOG.md).
