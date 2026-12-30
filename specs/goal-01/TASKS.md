# Implementation backlog

All tasks are pending a separate Stage 02 goal. Estimates and assignees belong to implementation planning. Dependencies and test obligations are fixed here so that an implementer can pick up a task and a reviewer can verify its exit.

| Task | Depends on | Deliverable and completion test |
| --- | --- | --- |
| T00 · Record entry decisions | Stage 01 review | Record CPython 3.14 approval and resolve Stage 02 entry items in the [decision log](../../evidence/goal-01/DECISION_LOG.md), version protocol and choose enforcement-capable host. Archive decision. |
| T01 · Public schema and fixtures | T00 | Versioned reset/stimulus/forecast/observed/ack/end contracts, canonical serialization and type validation. AC1, AC3 rejection matrix. |
| T02 · Graph and observed-diff oracle | T01 | Independent apply/diff implementations and exhaustive coordinate fixtures. AC1 includes round-trip and rename tests. |
| T03 · Private generator and splits | T01–T02 | Versioned counter-word generator, golden seed vectors, collision checks and sealed manifests. Independent reconstruction matches every public input. AC6. |
| T04 · Sequencer and sandbox | T01–T03 | One outstanding transaction, OS enforcement, forecast journal, write-only audit and rejected-read fixtures. Persistence method completes a sealed toy episode. AC3, AC5. |
| T05 · Prediction and credit | T02, T04 | Indexed/scan activation, sorted reduction, unknown expansion, counts, snapshot/version handling. Reproduce exact worked numbers and no-match case. AC2. |
| T06 · Bounded structural proposals | T05 | Ring, candidate keys, fit rescoring, nominated challenger and capacity replacement. Positive, adverse, empty and overflow fixtures satisfy AC4. |
| T07 · Gate and recovery | T04–T06 | Prospective selection, atomic archive/commit, frozen/adaptive permissions. Kill at each commit boundary. AC3, AC4, AC7. |
| T08 · Controls | T05–T07 | Implement B0–B4/A0–A4 and identity/shuffle controls. Test smoothed empty cells, first logistic update, shared initial checkpoint, A0=B1, A2=full, and B4 exhaustive fixed-bank selection, ties and unchanged frozen state. AC2, AC6. |
| T09 · Evidence and independent analysis | T03, T04, T07, T08 | Schema-validated run directory, score from public records, five-comparator median-bound/tie/failure fixtures, paired B4 chart regeneration, aggregate ledger reconciliation and byte-exact archive restore. AC5–AC7. |
| T10 · Locality and pilot | T08–T09 | Run paired size/density diagnostics and four exploratory worlds. Retain over-budget cases. Produce measured method-level runtime/storage projections and recheck host and archive quotas. Obtain owner approval of the global budget or revise/version the protocol before accessing confirmatory outcomes. |
| T11 · Confirmatory execution | T10, signed budget and protocol freeze | Lock commit/config, commit untouched seeds and run all paired methods. Archive every forecast/failure and publish H01 determination under frozen criteria. |
| T12 · Stage report | T11 | Report per-world distributions, independent discovery/superiority decisions, B4 comparison, costs and verified raw/derived artifact manifests. Record whether a new scoped goal is justified. |

The [plan](IMPLEMENTATION_PLAN.md) defines AC1–AC7. Hand-built fixtures may contain rules as independent test oracles. Production learner startup must contain zero target ARTs. Pilot, integration fixtures and final held-out groups each have separate identities and provenance.
