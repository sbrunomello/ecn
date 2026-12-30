# Goal 02 · E01 reference and exploratory pilot

The owner assigned implementation against merged Goal 01 at 3b50751. This assignment resolves O1 for E01 profile 1, protocol v2 and wire v1. The [mathematical reference](../goal-01/MATHEMATICAL_REFERENCE.md), [protocol](../goal-01/E01_PROTOCOL.md), [wire contract](../goal-01/ARCHITECTURE.md) and [AC1–AC7](../goal-01/IMPLEMENTATION_PLAN.md) apply in full. The [trace matrix](TRACEABILITY.md) maps each requirement to its verification.

Acceptance requires all engineering checks, a complete 92-job pilot with independent replay and two verified copies, all 44 main logical rows and all diagnostics. Preserve unsuccessful attempts and report descriptive pilot metrics for every world. The H01 decision requires a separate 32-world confirmation. T11 and T12 are outside this goal.

## Decisions and unresolved items

- O2 development pin CPython 3.14.6 Windows x64, standard library, isolated imports, setuptools wheel. Provisional packaging and paths. The pilot host and OS enforcement remain owner decisions.
- Use the wire prose for reset/end without step, one outstanding stimulus, and observed edits as an array of tagged tuples. Phase is external. Checkpoint versions count committed learning transactions. Use sorted JSON and explicit ordered arrays for tuple keys. Test recovery by replay from a stable prefix. A process pipe alone provides sequencing, while an OS sandbox must enforce access restrictions.
- A3 commits at the end of the inner block, with the predecessor serving the entire block. A4 retains the structural gate with zero counts. A1 uses literal pairs. The rename diagnostic applies to full ECN. Use fixed fit/inner blocks of 256, independent evaluation clones and no early stop.
- O3 requires separate owner approval after pilot. O4 and O5 remain deferred. No changes to the theory, selection thresholds or statistical family.
- Pilot requires approved host, isolation proof, two independent reservations of 96 GiB each and 8 GiB local staging, or an approved measured plan. Stop before seed creation until verified. Confirmation requires a new authorization and freeze.
