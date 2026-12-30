# Learning, plasticity and autonomous adaptation

Status: proposed mechanism specification v1.0.

## 1. Learning mechanisms

Parameter learning refines the predictive distributions of existing ARTs. Structural learning changes which ART templates and relational representations exist. They must be tested separately; improvements from parameter tuning are not evidence of structural discovery.

Every actual learning event must have an identifiable observation, prediction made before the outcome, observed outcome, update attribution, evidence provenance and model version. Prediction errors and missing coverage can trigger candidate discovery but are not proof of a new reliable relation.

## 2. ART life cycle

| Stage | Mechanism | Required evidence/control |
| --- | --- | --- |
| Genesis | Propose a context/event/edit template from actual observations | Bounded candidate search; provenance; no hand-coded target rule |
| Adaptation | Update outcome parameters with relevant new evidence | Prediction scoring, support, credit attribution |
| Consolidation | Admit a candidate as reusable knowledge | Prospective validation, retention and resource checks |
| Abstraction | Generalize, compose, merge or split templates | Test novel bindings, exceptions and competing interpretations |
| Pruning | Retire redundant or unsupported structures | Check rare cases, dependencies, retention and reversibility |

A candidate is not equivalent to a validated ART. Store candidates in bounded provisional state. An unknown outcome should be representable and handled without infinite loss or silent omission. Promote candidates based on specified prospective criteria, not merely repeated occurrence or apparent fit to the discovery set.

## 3. Candidate discovery

Given an observed before/after local edit and a permitted event:

1. Record the prediction and actual evidence.
2. Detect inadequate coverage, predictive error, recurring discrepancy or unnecessary complexity.
3. Propose candidate local patterns using only available observation structures, event compatibility and admissible edits.
4. Generate variable bindings and possible generalizations from recurrent patterns. Include negative examples and exceptions where observed.
5. Assign initial uncertainty; compare candidate and existing structures with declared fit/complexity criteria.
6. Monitor performance on subsequently observed outcomes distinct from the discovery evidence.
7. Accept, revise, keep provisional or discard according to a declared gate.

The exact candidate grammar, search algorithm, thresholds and unknown-outcome representation are unresolved research choices. Candidate creation must be budgeted to avoid combinatorial growth; log skipped candidates and time spent. Do not leak transform generators, labels or hidden task structure into the learner.

## 4. Abstraction and composition

An illustrative template generalization:

- Observed: releasing object A was followed by a downward displacement.
- Observed: releasing object B was followed by a similar displacement.
- Candidate: for an entity bound to variable x, under matching context, releasing x predicts a downward state change.

The variable-based relation must be tested on unseen identities and changed conditions. The hypothesis is not a universally true law, particularly when context is missing. Prediction of an observational association is not proof of causation.

Composition links compatible edits and contexts. A consolidated ART may summarize a recurrent sequence if the summary is predictive, retains necessary conditions, and produces net value under the selection criterion. Test cases where compositional generalization should fail (incompatible context, unknown intermediate state or conflicting edits).

## 5. Consolidation and selective forgetting

Monitor reliability, support, usage frequency, predictive relevance, computational cost and redundancy. Preserve provenance and confidence calibration. A rare useful ART must not be discarded simply because it is infrequently activated. Consider a provisional, active, retired or archived lifecycle and retention/rollback policies.

If a pruning or generalization candidate reduces resource cost but harms protected predictive cases or retained tasks beyond a prespecified tolerance, reject or defer it. Version structural changes to allow comparisons and rollback.

## 6. Three levels of autonomous adaptation

1. **Parametric adaptation:** eligible ART parameters change using evidence.
2. **Structural adaptation:** the system discovers, generalizes, combines, and removes ARTs without a human approving every individual proposal.
3. **Metacognitive adaptation:** MCR proposes changes to eligible learning, exploration, matching, scheduling or candidate-selection strategies and tests their effects.

In ECN, autonomous evolution refers to within-system adaptive change, not necessarily biological evolution, population-based selection or source-code rewriting. Genesis studies a different set of questions; do not equate ECN adaptation with evolutionary selection without a separate experiment.

## 7. Metacognitive regulation (MCR)

Observe measurable internal diagnostics: predictive error, calibration, knowledge coverage, inconsistency, retention, matching cost, memory growth and budget consumption. A strategy proposal may adjust approved weights, thresholds or choose among declared alternatives. It must not modify evaluator data, acceptance criteria, integrity kernel, permissions or hard budgets.

A candidate evaluation uses a stable predecessor checkpoint and equivalent evidence/resource conditions. Use an inner validation stream for selection; reserve a separate evaluation suite for scientific claims.

Suggested acceptance structure:

$$
\operatorname{Accept}(M') =
[\operatorname{gain}_{validation}(M',M)\ge\epsilon]
\wedge[\operatorname{retentionLoss}\le r]
\wedge[\operatorname{resources}\le B]
\wedge[\operatorname{invariantsValid}].
$$

This is a gate schema, not a chosen metric or numerical threshold. Different proposals may target quality or efficiency subject to non-inferiority on protected measures. Define gains, tolerances, run counts and comparison budgets before evaluation.

## 8. Autonomous cycle

Observe or explore permitted events; identify limitations; propose a bounded change; evaluate against a frozen predecessor; accept or reject; record evidence and continue. On invalid state, failure or regression outside the configured tolerance, preserve the stable checkpoint and reject/quarantine the candidate.

Do not assume indefinite improvement. Limited experience, nonstationary environments, irreducible uncertainty, resource ceilings and poor candidate proposals can prevent progress. The scientific requirement is measured improvement in controlled tasks, including null or negative outcomes.

## 9. Immutable kernel and permitted adaptation

The operational kernel is fixed during an experiment. Allowed adaptation is restricted to the declared knowledge representation and eligible strategy parameters/alternatives. The kernel must enforce finite execution budgets, permitted actions, graph validity, checkpoint consistency, isolation of simulations and independent evaluation.

No autonomous modification of executable code, monitoring, evaluation data or action permissions is required for the proposed theory. Start within simulated environments; review any later expansion of capabilities separately.
