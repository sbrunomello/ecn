# Stage 02 implementation plan · pending owner approval

**Entry gate.** The owner reviews the [reference specification](SPEC.md), [ADR](TECHNOLOGY_DECISION.md), [preregistration proposal](E01_PROTOCOL.md) and [open decisions](../../evidence/goal-01/DECISION_LOG.md). Record the decision and issue a separate implementation goal. This document is a work order for that future goal.

## Delivery sequence

| Milestone | Dependency | Reviewable increment and exit |
| --- | --- | --- |
| M1 Contracts and independent oracles | Approved schema and environment | Literal fixtures for reset, edit, eligibility, mixture, validation and exact statistics. Independent scorer consumes public records. |
| M2 Isolated substrate | M1 | World generator, sequencer, immutable kernel, journal and trivial persistence method exchange a complete episode. Confirm leak barriers and deterministic restart. |
| M3 Parameter-learning reference | M2 | Background and fixed ART conformance fixtures, exact role binding, local/scan equality, smoothed concrete outputs and attributed updates. Fixed templates exist only inside tests. |
| M4 Structural reference | M3 | Genesis from fit evidence, bounded nomination, shadow isolation, admission, retirement and rollback. Empty production startup verified. |
| M5 Comparators and recorder | M2–M4 | B0–B4, A0–A4 share a runner with matched permissions. Independent analysis reproduces primary contrasts from archived forecasts and public diffs. |
| M6 Pilot, freeze and confirmation | All AC engineering tests below | Four pilot worlds exercise boundary cases and enforce ceilings. Reconcile the complete job matrix and archive projections, obtain the signed global budget, register analysis and seal new independent worlds. Run all required methods and report results at the H01 gate. |

## Acceptance criteria and future tests

| ID | Required verification | Pass rule |
| --- | --- | --- |
| AC1 · graph | Enumerate all six-bit local feature states and all five edits. Include reverse-edge asymmetry, aliasing, missing IDs, duplicate edges, stale revision and graph reset. | Every legal edit gives one unique diff and preserves the schema. Every invalid edit rolls back without graph or knowledge mutation. Token bijection commutes with every legal edit. |
| AC2 · predictor | Hand-computed mixture and responsibility fixtures in the [math reference](MATHEMATICAL_REFERENCE.md), cold start, no-match, overlap and all unknown sublabels. Compare sorted binding sets and predictions against a full scan. | Five finite positive probabilities sum to one within 1e-12. Credit sums to one within 1e-12. Fixture error at most 1e-12. Same-host scan and index produce identical model and prediction digests. |
| AC3 · ordering and isolation | Delay forecast, duplicate/alter acknowledgments, send future revision or additional private field. Try forbidden artifact reads with a synthetic seed canary. Hash frozen knowledge before and after. | No outcome released before journaled forecast and score. Schema rejects forbidden fields. Unauthorized resources are inaccessible. Frozen digest identical, though graph revision advances. Exactly-once replay or explicit failure. |
| AC4 · plasticity | Replay an observed discrepancy and later contradictions, duplicate proposals, empty evidence, a full store and a rare opcode regression. Test both sides of every threshold and interrupted promotion. | Caps and phase permissions hold, de-duplication deterministic, no fitting on inner outcomes. Positive fixture promotes with provenance, harmful candidate is rejected, predecessor restores exactly. A0 cannot create a template. |
| AC5 · cost and evidence | Exercise exact-limit and one-over-limit cases for memory, journal size, binding/candidate storage and deadlines. Compare counted operations against a tiny manually enumerated trace. | Overflows have their declared skip or terminal reason. Failures remain in denominator. All methods share actual stimulus/diff digests and budget policy. Index, validation and recording overhead appear in totals. Reconcile 396 logical main records, 360 unique main jobs and 52 diagnostics. A synthetic over-budget projection blocks release before access to confirmation. |
| AC6 · scientific protocol | Validate generator support, deterministic draw order, group disjointness, independent seeds, schedules, freeze and comparator training permissions. Test B4 cold start, fit-only counts, exact score/ties, both polarities, five-label output, token-renaming invariance and frozen checkpoint equality. Test synthetic loss arrays with ties and missing rows. | Independent scorer reproduces paired world contrasts and confidence bounds. The ninth-order bound and five adjusted tails agree with enumeration. A fixture with discovery passing and a B4 bound at the margin preserves the discovery result and withholds the superiority claim. Incomplete data block positive findings. H01 result is determined only by the [protocol gates](E01_PROTOCOL.md). |
| AC7 · replay | Resume at a pending forecast, immediately before candidate promotion and after an empty edit. Regenerate traces and figures from clean snapshots. | Same-host uninterrupted and resumed deterministic records match byte-for-byte. Restore both archive copies, verify decoded and stored digests, and reproduce per-world B4 contrasts, summary tables and comparative charts. Only measured timing/RSS fields may differ. |

Scientific disconfirmation is a reportable Stage 02 outcome even when every engineering test passes. Conversely, prediction improvements cannot compensate for a failed barrier or corrupted trace.

## Build and run contract

Goal 01 produces documentation. Repository checks runnable now are in the [validation report](../../evidence/goal-01/VALIDATION_REPORT.md). The following commands are a **future CLI acceptance contract**, for the approved CPython 3.14 reference implementation. Stage 02 must provide the package, environment lock and manifest paths before these commands can run.

```sh
python -m build --wheel
python -m unittest discover -s tests -v
python -m ecn.runner pilot --config configs/e01-v2.json --manifest private/pilot.json
python -m ecn.runner confirm --config configs/e01-v2.json --manifest private/confirm.json
python -m ecn.analysis reproduce --run-dir evidence/runs/E01
```

The manifest launcher is evaluator-only and imports the archived canonical seed table. A learner process receives only its approved package and public pipe handles. Choose a build backend, locked tooling and pilot host in M1. Any later migration requires profile and experiment evidence under the accepted ADR. See [task dependencies](TASKS.md).
