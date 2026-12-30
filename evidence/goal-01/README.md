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

The independent analyst should be able to regenerate a world from its private seed, regenerate summary metrics from stored public observations and forecasts without running a learner, and reproduce the published figures from those metrics. Use append-only raw files and a new version for each derived analysis. Timing fields have a separate digest from deterministic semantic records.
