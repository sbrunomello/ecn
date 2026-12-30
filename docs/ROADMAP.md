# Research roadmap

Status: Stage 00 documentation baseline. No implementation or experimental results are present. Goal identifiers below are planning labels, not evidence that a Codex goal has been started.

## Stage 00 — Theory and specification

- Canonical core concept: ARTs and hybrid relational representation.
- Proposed mechanisms: localized inference, learning/plasticity, integrated memory, motivation, simulation and metacognitive adaptation.
- Falsifiable hypotheses, experiment design and constraints.

Gate: owner reviews documentation and confirms next design choices. Resolve gaps explicitly. Programming language, runtime/encoding, persistence technology and license remain open.

## Stage 01 — Formal reference model and E01 design

- Select a minimal concrete graph/edit representation and event/observation interface.
- Define the initial ART context/matching grammar, probability model, combination/credit policy and candidate discovery budget.
- Specify a reproducible E01 world, evaluation split, baselines, metrics and preregistered criteria.
- Compare implementation technology candidates against reproducibility, profiling, maintainability and expected workload; obtain approval before locking a choice.

Gate: reviewed technical design, interfaces, precise experiment protocol and implementation goal. No requirement to demonstrate all cognitive functions at this stage.

## Stage 02 — Minimal reference implementation and discovery (E01)

- Implement only the validated minimum: graph/edit semantics, event processing, ART inference, online parameter updates, bounded candidate discovery, evidence log, reproducible experiment runner and relevant baselines.
- Enforce deterministic ordering, invariants, budgets and separate learner/evaluator.
- Add unit, integration and reproducibility tests.
- Execute E01 and report positive or negative findings.

Gate: reliable experimental substrate plus interpretable E01 results. Revise the design if discovery fails; do not claim milestones by construction.

## Stage 03 — Abstraction and continual learning (E02/E03)

- Test variable binding, structural generalization, composition and negative controls.
- Evaluate regime adaptation, consolidation/pruning, retained task performance and persistence/resume.
- Measure structure growth, evidence cost and forgetting.

Gate: report independent results and ablations; refine or reject hypotheses and mechanisms as needed.

## Stage 04 — Internal simulation and planning (E04)

- Add isolated hypothetical state with bounded rollout/search.
- Evaluate uncertainty-aware decisions and multi-step task utility against simpler equal-condition controls.
- Test that observed state and empirical evidence cannot be corrupted by simulation.

Gate: report planning quality, action/compute cost, uncertainty and limitations.

## Stage 05 — Metacognitive regulation and autonomous adaptation (E05)

- Define eligible strategy changes and independent acceptance gates.
- Implement stable checkpoints, candidate isolation, comparison, rejection and rollback under an immutable runtime kernel.
- Compare adaptive and frozen systems on separate future tasks.

Gate: independent evidence of gains (or documented null/negative results), validated retention and bounded execution.

## Stage 06 — Scalability and comparative evaluation (E06)

- Stress sparse and dense event regimes, growing graphs and structural churn.
- Compare local indexing against matched global recomputation, and compare suitable external reference models.
- Profile total resource use and quality; assess trade-offs, failure modes and repeatability.

Gate: publish reproducible comparative findings, including the cases where locality fails.

## Beyond the initial program

Only after results justify expansion: richer perception/grounding, multi-modal observations, language, real-world embodiment or broader generalization. Each expansion requires a new scoped hypothesis, capability constraints and evaluation design. No milestone promises consciousness, AGI or unrestricted autonomy.
