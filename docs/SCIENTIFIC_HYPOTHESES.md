# Scientific hypotheses

Status: all hypotheses untested. Identifiers are stable; version any material revision. See [Experimental protocol](EXPERIMENTAL_PROTOCOL.md) for planned tests.

## H01 — Discovery of relational transformations

**Prediction:** ECN will learn predictive ARTs from observable event/outcome evidence without receiving the hidden transition rules.

**Evaluation:** E01, prequential and frozen held-out prediction under equal information and observation budgets. Compare with persistence, frequency and contextual/tabular predictors; add a fixed-structure learner.

**Evidence sought:** improved prediction of previously unseen outcomes/instances, valid uncertainty, evidence that useful ARTs were discovered rather than initialized as solutions.

**Disconfirmation:** no meaningful gain over prespecified baselines or predictions attributable to leaked rules, feature engineering containing answers, or memorization alone.

## H02 — Compositional and structural generalization

**Prediction:** Abstracted or composed ARTs can reuse learned relations in held-out entity bindings and novel valid combinations.

**Evaluation:** E02 with group-disjoint entities, contexts/compositions held out by construction, and negative controls using incompatible conditions. Compare full ECN against instance-only and no-composition variants.

**Evidence sought:** improved predictive quality or reduced samples/resources on novel combinations at matched quality, including calibrated treatment of unknown cases.

**Disconfirmation:** improvement only on seen combinations, brittle overgeneralization, or no advantage over simpler comparable learners.

## H03 — Localized computational efficiency

**Prediction:** In environments where changes are sparse/local, indexed event-driven ART activation can reduce total computation relative to comparable full recomputation.

**Evaluation:** E06 and an early E01-E02 locality microbenchmark. Compare matched transition semantics and predictive quality under indexed-local and global-scan strategies; also compare with suitable non-ECN models.

**Evidence sought:** smaller total executed work, time or memory at equivalent predictive quality across graph sizes/event densities; include matching, indexing and propagation overhead.

**Disconfirmation:** savings disappear when overhead is counted, accuracy degrades beyond the prespecified tolerance, or graph growth causes a worse efficiency trade-off. The hypothesis is conditional on local/sparse changes, not a universal complexity claim.

## H04 — Continual adaptation and retention

**Prediction:** ECN can accommodate changes and new knowledge while preserving useful previously learned transformations.

**Evaluation:** E03 with sequential regimes, recurring tasks, and held-out retention probes; compare with no-structural-adaptation and appropriate online/replay controls.

**Evidence sought:** lower adaptation cost or better retained performance under matched observation and compute budgets. Report old-task and new-task performance independently.

**Disconfirmation:** persistent catastrophic forgetting, severe growth, inability to adapt, or no credible advantage over matched simpler baselines.

## H05 — Internal simulation and planning

**Prediction:** Bounded composition of reliable ART predictions enables better decisions on tasks that require multi-step consequences.

**Evaluation:** E04 with previously unseen initial states/goals and multi-step tasks. Compare with reactive, greedy one-step and bounded random-policy controls under declared action and compute budgets.

**Evidence sought:** improved task return/success, valid model calibration and efficient action/compute usage without treating imagined outcomes as observed.

**Disconfirmation:** no benefit versus equal-budget controls, failure due to compounding prediction error, or gains only from greater compute or privileged information.

## H06 — Autonomous metacognitive improvement

**Prediction:** Bounded structural and metacognitive adaptation can improve a measurable capability without human adjustment during the run.

**Evaluation:** E05 with frozen predecessor and no-MCR strategy baselines, randomized seeds, inner-validation selection, and independent final evaluation. Include regressions, rejection and rollback.

**Evidence sought:** repeatable improvement on protected future tasks under resource limits, documented autonomous changes, retained capability and enforced invariants.

**Disconfirmation:** improvements only on data used to select changes, external manual tuning mislabeled as autonomous adaptation, unstable alterations, loss of retained capabilities, or budget breaches.

## Interpretation rules

These are operational research predictions; no hypothesis is presumed true. Before conducting each confirmatory experiment, freeze the primary metric, effect size or non-inferiority margin, confidence procedure, comparison set, budgets, seeds/splits and stopping conditions. Values are intentionally not invented before the task scale and pilot protocol are specified.

Differentiate exploratory and confirmatory results. Report effect sizes, uncertainty, variance, failures and adverse cases. A positive result in one synthetic world does not establish general intelligence or unrestricted transfer.
