# Goal 01 evidence index

**Evidence class** Design and document validation only. For a technical presentation, start with the one-event [worked example](../../specs/goal-01/MATHEMATICAL_REFERENCE.md) and the five rendered figures below. For a scientific account, follow the [requirements map](../../specs/goal-01/TRACEABILITY.md) through the [preregistration proposal](../../specs/goal-01/E01_PROTOCOL.md). The figures illustrate the proposed implementation.

| Artifact | Use |
| --- | --- |
| [Timeline](TIMELINE.md) and [decision log](DECISION_LOG.md) | Reconstruct what was reviewed, chosen, rejected or left open. |
| [Validation report](VALIDATION_REPORT.md) and [checks](artifacts/VERIFICATION.md) | Reproduce document, diagram, arithmetic and scope checks. |
| [Repository record](artifacts/REPOSITORY.md) and [final report](FINAL_REPORT.md) | Locate the baseline, immutable design revision, final reviewed diff and publication record. |
| [Logical architecture](artifacts/logical-architecture.svg) and [isolation boundary](artifacts/isolation.svg) | Explain component ownership and the restricted evaluator interface. |
| [Event sequence](artifacts/event-sequence.svg), [ART lifecycle](artifacts/art-lifecycle.svg) and [learning cycle](artifacts/learning-cycle.svg) | Explain one forecast, one promotion and the order of a discovery epoch. |
| [Mathematical derivations](../../specs/goal-01/MATHEMATICAL_REFERENCE.md) and [technology matrix](../../specs/goal-01/TECHNOLOGY_DECISION.md) | Cite versioned equations, exact examples, weighted judgments and source links. |

Mermaid sources live with the [architecture](../../specs/goal-01/ARCHITECTURE.md). Cite the repository revision and the caption “proposed E01 design” when reusing figures. Raw logs from future experiments belong in separate run directories.

## Future experiment archive contract

For each attempted method/world, successful or failed, preserve the following versioned UTF-8 records. Use lossless round-trip probability serialization. Every row carries protocol/configuration identity, method, world, phase, episode and step where applicable. Private join keys are added by the evaluator at rest.

| Run-relative file | Minimum fields and reproduction use |
| --- | --- |
| manifest.json, config.json | Git SHA/tree, immutable package/environment/host identifiers, variant, cohorts, event and resource limits, permitted updates, exploratory flag, start/end UTC, exit status and deviation reasons. |
| private/seeds.tsv, splits.json | Exact ordered seeds, stream schema and generator version in restricted storage. Public commitment, group counts, split digests and release conditions. Never put credentials in an archive. |
| observations.jsonl, predictions.jsonl | Initial snapshots, ordered pre-state revisions, stimuli, original forecast bytes, evaluator journal sequence, model version, actual diffs and feedback sequence. Reconstruct every scored state. |
| structure.jsonl, credit.jsonl | Discovery evidence IDs, symbolic key, previous/new model digest, change kind, initialization statistics, responsibility, candidate scores, cap skips, decision and rejection reason. |
| checkpoints/, resources.jsonl | Stable checkpoint and format version, deterministic state digest, index accounting, counts, elapsed/CPU breakdowns, peak RSS, actual storage, timeouts and failure prefixes. |
| metrics.jsonl, summary.json | Raw per-event losses or their reproducible joins, per-world contrasts, all baselines and ablations, denominators, uncertainty, outcome against thresholds and incomplete cases. |
| figures/, plot-spec.json, environment.lock | Machine-readable plotting recipe with input hashes, axes, grouping, units, ordering, intervals, command and renderer version. Archive exported visuals and regenerated-data checks. |
| checksums.txt | Relative path, byte count and SHA-256 of finalized files. Record private-file commitments separately from public data. |

## Program-level records for protocol v2

These are future artifact schemas. A missing measurement is null with a reason. Group worlds by cohort. Use bytes, CPU seconds and elapsed seconds as machine units and expose GiB/hours only in display columns.

| File | Key and required content |
| --- | --- |
| program-budget.json | Protocol/config digests, approval identity/time, host survey, usable CPU/RAM/archive quotas, signed maxima, pilot actuals, projection formula/inputs, central and stress estimates, reservations, freeze and stop decisions. |
| executions.jsonl | One logical method/world/work-package row with planned ID, physical job ID, alias target for A0, attempt, status (planned, running, complete, failed, unstarted), time interval, input/checkpoint digests, phase permissions, learner/supervisor CPU and peak RSS, wall time, raw/stored bytes, recorder/compressor/transfer overhead, stop reason and journal prefix. Ancillary jobs have their own physical IDs. |
| aggregate-resources.json | Totals by method, world, cohort and work package plus program totals, planned/completed/failed/unstarted counts, alias links, physical CPU sum, serial elapsed and calendar makespan, peak simultaneous occupancy per volume, cumulative bytes written/transferred and retained unique/replicated bytes. Deduplicate physical job IDs before summing and use measured peaks. Reconcile totals to executions and storage manifests. |
| b4-selection.jsonl | Per fit selection: opcode, fit cursor, cumulative count/checkpoint digest, candidate score representation, selected feature or true, head tuple and tie outcome. Recompute from real fit observations with the specified tie order. |
| paired-frozen.jsonl, decisions.json | Per world and B0–B4 store both losses, difference, denominators and status. Store all five order bounds, raw/adjusted sign tails, individual and joint superiority decisions, separate discovery result and lineage/ablation support. Keep adaptive summaries under a separate phase key. |
| storage-manifest.jsonl | Artifact ID, restricted or publishable classification, immutable object locator/version, run/job/attempt ID, chunk order and logical event range, logical and stored byte counts, SHA-256 of both byte streams, codec/version/settings, primary/mirror verification times, retention owner and restore status. |

**Charts.** Produce paired world-level difference plots for all five comparators on a shared bits/event axis, marking zero, 0.05 and each simultaneous lower bound. Include a paired ECN/B4 scatter with identity line and a per-method CPU/storage chart from physical records. Display denominators and missing worlds. Preserve the input rows, plotting recipe, locked environment, export commands and SVG/PNG outputs. Link illustrative event and ART timelines to original trace ranges so that article figures, slides and documentary sequences can be independently reconstructed.

**Archiving and retention.** Commit small manifests, budget decisions, summaries, recipes and selected lightweight figures to Git. Put raw observations, forecasts, per-event credit, predictions at failures, checkpoints, large figures and derived media in versioned access-controlled archival storage outside Git. Use chunked lossless gzip (or identity when smaller), preserve exact original bytes and ordered chunk maps, and verify encoded and decoded SHA-256 on both independent copies before releasing local staging. Keep private seeds and locators under evaluator access controls. Keep failed prefixes and complete evidence for the lifetime of associated scientific claims and publications. A custodian records retention terms before confirmation, performs a restore drill before evidence acceptance, and periodically checks both replicas. Move older payloads to verified cold storage with manifest continuity. Any later disposal requires owner review and an explicit record of its impact on reproducibility.

The independent analyst should be able to regenerate a world from its private seed, regenerate summary metrics from stored public observations and forecasts without running a learner, and reproduce the published figures from those metrics. Use append-only raw files and a new version for each derived analysis. Timing fields have a separate digest from deterministic semantic records.
