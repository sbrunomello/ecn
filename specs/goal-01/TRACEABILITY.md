# Traceability · canonical baseline to future evidence

Baseline `b6699a807804c0e18c5ccb31bc9c37ac7f09017e`. R identifiers are defined in the [scope](SPEC.md), AC identifiers in the [acceptance plan](IMPLEMENTATION_PLAN.md), and T identifiers in the [backlog](TASKS.md). “Covered” below means a design and a future test exist. Execution evidence is a later stage.

| Canonical source and reviewed concern | E01 disposition and mechanism | Requirement → acceptance → future test |
| --- | --- | --- |
| [AGENTS](../../AGENTS.md), [README](../../README.md) · authority, bounded research, approval, equal information and claim discipline | Owner-approved CPython 3.14 reference ADR, empty initialization, isolated evaluator, owner review and independent scoring. | R03/R06/R07 → AC3/6/7 → T00/04/09 |
| [Theory §§1–4](../../docs/THEORY.md) · ART unit, hybrid structure, continuous adaptation, plasticity and empirical comparisons | Discrete context/edit signatures, smoothed distributions, fractional counts, versioned prospective admission. | R02/R04/R06 → AC2/4/6 → T05/06/08 |
| Theory §§5–7 · declared priors, causal limits, related work, locality conditional | Complete graph interface and role priors; unknown private parameters; locality pilot with total costs. Predictions on observational streams carry no causal conclusion. | R01/R05/R06 → AC1/5/6 → T02/03/10 |
| [Mathematical model §§1–3](../../docs/MATHEMATICAL_MODEL.md) · state, binding, finite admissible transformations, overlap, ordering and localized activation | [Formal state and mixture](MATHEMATICAL_REFERENCE.md), directed edits, stop at endpoints, versioned transaction. | R01–R03 → AC1–3 → T01/02/04/05 |
| Mathematical model §§4–5, 9 · unknown, prediction error, credit, structural complexity and unresolved choices | Catch-all expanded on a common alphabet, base-2 loss, responsibilities and explicit surrogate with protected retention. | R02/R04 → AC2/4 → T05–T07 |
| Mathematical model §§6–8 · simulation, utility and memory | Operational bindings, bounded actual evidence and reusable templates. Future simulation, decision utility and MCR depend on H05/H06. | R04/R07 → AC4/7 → T06/07; later E04/E05 |
| [Architecture §§1–3, 6](../../docs/COGNITIVE_ARCHITECTURE.md) · domains, event cycle, memory, persistence and implementation independence | [Logical ownership, messages, audit and checkpoint](ARCHITECTURE.md), frozen observations with read-only knowledge, [ADR](TECHNOLOGY_DECISION.md). | R03–R05/R07 → AC3–5/7 → T04–T09 |
| Architecture §§4–5 · simulation and metacognition | Passive experiment. Immutable kernel restricts mutation to declared structures; no rollout or strategy writer. | R07 → AC3/4 → T04/07; later E04/E05 |
| [Learning §§1–5](../../docs/LEARNING_AND_EVOLUTION.md) · provenance, genesis, adaptation, generalization, selection, retirement | Real-event origins, separate shadow statistics, equality literals, held-out bindings, protected validation strata, retirement at capacity. | R02/R04 → AC2/4/6 → T05–T08 |
| Learning §§6–9 · bounded autonomous changes, retention and rollback | Frozen predecessor, limited candidate space, immutable phase and budgets. Strategy adaptation deferred. | R04/R07 → AC3–5/7 → T04/06/07 |
| [Experimental protocol §§1–4](../../docs/EXPERIMENTAL_PROTOCOL.md) · H01 first, equal access, splits and targeted controls | [E01 protocol](E01_PROTOCOL.md) pairs ECN with B0–B4 on identical worlds, separates fit/inner/frozen/adaptive permissions, and includes a fixed-bank grammar match and five ablations. | R05/R06 → AC3/5/6 → T03/08/10/11 |
| Experimental protocol §§5–7 · calibration, resources, reproducibility, adverse outcomes, stopping | Bit loss, Brier, reliability, signed whole-program budget, failed attempts, immutable raw/encoded hashes, per-method/world ledgers and reproducible comparison charts. | R05–R07 → AC5–7 → T09–T12 |
| [Roadmap, Stages 00–06](../../docs/ROADMAP.md) · stage boundaries | Stage 01 ends in design review. Stage 02 implements and tests H01. Later experiments retain their individual gates. | R06/R07 → AC6/7 → T00/11/12 |
| [Glossary](../../docs/GLOSSARY.md) · event, ART, unknown, activation, memory, autonomy and hypothesis | Terms specialized to an explicitly finite E01 profile. Epistemic status, control boundaries and real-evidence provenance survive serialization. | R01–R04/R07 → AC1–4/7 → T01/05/07 |

## Hypothesis ledger

These stable identifiers and their disconfirmation conditions derive from the [canonical hypotheses](../../docs/SCIENTIFIC_HYPOTHESES.md). Only H01 receives a confirmatory test here.

| Hypothesis | Proposed mechanism or explicit stage allocation | Acceptance evidence and future test |
| --- | --- | --- |
| H01 · discovery | Empty learner, parameter learning and evidence-born ARTs | AC2–AC7, T05–T12. Two findings: useful structural discovery from lineage, new bindings and A0/A1, and comparative superiority from five Bonferroni-corrected frozen contrasts including B4. Either gate can fail independently. |
| H02 · generalization | Role abstraction is needed to test H01 on new IDs. Composition and novel combination transfer require E02. | Future E02 compare held-out compatible combinations and incompatible contexts to instance-only/no-composition. No E01 success criterion claims H02. |
| H03 · locality | Indexed vs global scan with identical predictions in E01 pilot | AC2/5, T08/10. Preserve full overhead and size/density curves. E06 must test cost at matched quality over broader scales. |
| H04 · adaptation | Local retention gate in E01; multi-regime adaptation belongs to E03. | AC4/7, T06/07 for safety only. E03 requires old/new regime scores and forgetting against matched online/replay controls. |
| H05 · planning | Isolated hypothetical trajectories and decision utility deferred. | E04 requires multi-step return, uncertainty and action/compute budgets versus reactive, greedy and random controls. |
| H06 · metacognition | Fixed policy, bounded structural proposals in E01. Meta-strategy changes deferred. | E05 requires independent gains over stable predecessor/no-MCR, retained performance and safe rollback. |

The [decision log](../../evidence/goal-01/DECISION_LOG.md) distinguishes profile choices, unresolved owner decisions and open scientific questions. The [validation report](../../evidence/goal-01/VALIDATION_REPORT.md) addresses specification consistency.
