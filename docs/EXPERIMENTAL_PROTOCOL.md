# Experimental protocol

Status: research plan v1.0; no experiments executed. Concrete preregistrations must precede confirmatory runs.

## 1. Objective

Evaluate ECN mechanisms incrementally in bounded, reproducible simulated worlds. Keep the learner interface and the evaluator/ground truth separate. Do not start with language generation or general-purpose autonomy; isolate the scientific mechanism under test.

## 2. Experiment sequence

| Experiment | Design | Primary hypotheses |
| --- | --- | --- |
| E01 Discovery | Procedurally generated attributed entities/relations affected by hidden local transformations; predict the next observable edit before feedback | H01 |
| E02 Generalization | Hold out entity identities, compatible compositions and selected contexts; add incompatible-context controls | H02 |
| E03 Adaptation | Change or introduce transformation regimes across a stream; measure old and new performance with recurring probes | H04 |
| E04 Planning | Bounded interactive world with achievable multi-step goals and hidden transitions; compare simulation vs reactive policies | H05 |
| E05 Autonomous adaptation | Candidate structural/meta changes against frozen checkpoints and no-MCR baselines in independent future test regimes | H06 |
| E06 Scalability | Vary graph size, topology, event locality, density and dynamics under matched prediction quality and resource budgets | H03 |

E01 should be small enough to inspect the complete learning trace and independently verify forecasts. A simple initial family could contain typed entities, attributes and connectivity, with generic event descriptors and hidden rules that mutate local attributes/relations or produce no change. Randomize rule parameters and entity identity mappings in the generator. The learner sees only permitted observations and events, not hidden rule IDs, environment source internals, seeds encoding answers, or evaluator queries. The exact generator is a design proposal to review, not an implemented environment.

## 3. Evaluation design

- Separate generator/evaluator and learner APIs. Provide all compared methods the same observable input, action constraints, and feedback.
- Document all priors: entity and event representation, supplied attributes, relations, permitted action grammar, initialization and preprocessing. No task-specific transition semantics supplied as learner rules.
- Distinguish discovery/training streams, inner validation used for model selection (including autonomous selection), and untouched final evaluation. Use group-based splits whenever identities, regimes or compositions must be unseen; do not rely only on random row splits.
- For online evaluation use predict-then-observe scoring. Frozen evaluation prohibits learning; adaptive evaluation permits sequential feedback only after scoring each prediction. Report separately.
- Fix and version seeds, generator, configuration, protocol, resource budgets and baseline settings before confirmatory execution. Separate exploratory pilot runs from confirmation; never tune on final evaluation.
- Report repeated independent runs with uncertainty intervals and paired comparisons where appropriate; define the number of seeds and statistical method in the experiment-specific preregistration.
- Specify task success, calibration, non-inferiority thresholds, tolerances, stop conditions and treatment of failures before reporting claims. No numeric pass thresholds are asserted in this v1.0 plan.
- Ensure failures, timeouts, invalid candidates and resource-exhausted runs remain in the record. Define handling of incomplete runs rather than silently dropping them.
- Use bounded action sets, time/depth/candidate/memory limits and an independent validator. No unbounded external access.

## 4. Baselines and ablations

Select baselines appropriate for the task and input representation. At minimum consider persistence/no-change, empirical frequency/contextual lookup, and a simple online learned predictor. For graph and sequence tasks consider matched graph-based and small recurrent/stateful models when feasible. For planning compare one-step greedy, reactive and random policies. Match data quantities, allowed observations/actions and report compute/parameter budgets; do not force an unsuitable baseline merely because it is weak.

Mandatory targeted ablations where mechanisms exist:

- Fixed topology or no candidate discovery.
- No abstract variable binding/composition.
- Full graph scan vs indexed/local activation with equivalent prediction semantics.
- No structural retention or no candidate consolidation, as applicable.
- No simulation or one-step-only prediction.
- Fixed metacognitive policy vs adaptive strategy.

Control for differences in initialization, training steps, memory allocation, predictor competence and compute. More capable performance under more resources is not evidence of efficiency unless the resource/quality trade-off is reported.

## 5. Metrics

| Category | Measure |
| --- | --- |
| Predictive quality | Mean negative log likelihood, accuracy/F1 as appropriate, edit-level precision/recall |
| Calibration | Brier score for applicable categorical probabilities; reliability curves/other declared calibration metrics |
| Sample efficiency | Prediction quality vs observed events; events to a prespecified quality target |
| Generalization | Held-out entity/context/composition/regime performance |
| Continual learning | New-task performance, old-task retention, forgetting and recovery cost |
| Planning | Success/return, action count, planning nodes/rollouts, decision latency |
| Locality | Candidate matches, actual ART activations, affected entities/edges, propagation depth, fraction of graph touched |
| Resource cost | Total train/inference time, peak/resident memory, stored model/evidence size; hardware/software configuration |
| Structure | Active/candidate/retired ART count, graph size, creation/merge/prune rates, redundancy and growth |
| Metacognition | Candidate acceptance/rejection, regressions/rollback, calibration and independent improvement vs frozen predecessor |

Choose primary metrics before the run. Report distributions and uncertainty, not only best-case results. Accuracy and resource usage should be compared at matched quality or on a Pareto frontier; count storage, index maintenance, scheduling, candidate generation, validation and simulation costs.

Use a versioned ground-truth evaluator to score actual observable outcomes, not a privileged representation within the learner. If state is partially observable, score observable predictions appropriately and declare what cannot be known.

## 6. Reproducibility record

Each run should include:

- Experiment ID and protocol version, hypothesis, exploratory/confirmatory flag.
- Git commit, model/algorithm variant, configuration and environment/dependency versions.
- Random seeds, generator version and data/split identifiers; hide held-out labels and generator secrets from the learner.
- Observation/event and action interface, learning permissions and declared priors.
- Initialization/checkpoint identity, budget/time limits and actual resource consumption.
- Predictions before feedback, actual outcomes, score records, and model change/provenance logs subject to declared retention.
- Final metrics, uncertainty, baselines, ablations, failures, deviations and interpretation.

A replay/resume test should reproduce results under the same deterministic configuration when the chosen algorithm/runtime permits it. Otherwise report nondeterminism and measured repeatability. Keep canonical research findings linked to immutable run artifacts and commit IDs.

## 7. Acceptance and stopping

An experiment is complete when the frozen protocol has run, required data and logs are retained, metrics and uncertainty are reported, and findings are interpreted against the hypothesis. Completion does not imply a positive result.

Stop when configured finite resource limits are reached or invariants are violated. Do not extend limits just to obtain a favorable outcome without marking the change and rerunning under a new protocol.

The first implementation goal should define the precise E01 world, graph/edit schema, reference ART predictor, matching/learning approach, candidate budgets, baselines, metrics and thresholds. It should not implement later planning or metacognitive evolution ahead of evidence.
