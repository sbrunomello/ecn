# Cognitive architecture

Status: logical architecture v1.0. Domains below are conceptual responsibilities, not prescribed source folders, services or technologies.

## 1. Domain responsibilities

| Domain | Responsibility | Boundary |
| --- | --- | --- |
| Observation interface | Normalize domain observations/events, preserve ordering and provenance | Never reveal hidden evaluation rules |
| Relational state | Maintain valid attributed graph, identities, relationships and graph edits | Distinguish observed, inferred and unknown data |
| ART network | Store templates, parameters, candidate metadata and evidence links | No task-specific built-in transition library |
| Activation and scheduling | Match local contexts, schedule bounded propagation, record work | Deterministic when configured; no unbounded cascade |
| Prediction and inference | Combine compatible ART predictions and express uncertainty | Never present unverified predictions as observations |
| Learning | Update parameters from actual evidence; propose structural changes | Respect prediction-before-observation and split boundaries |
| Memory | Retain knowledge, operational activation and episodic evidence | Provenance and retention policy are explicit |
| Simulation and planning | Explore temporary state trajectories and rank permitted alternatives | No mutation of observed graph or empirical evidence |
| Metacognitive regulation (MCR) | Assess uncertainty/coverage, propose eligible strategy changes | Bounded, validated, reversible proposals |
| Integrity kernel | Enforce schemas, budgets, permissions, checkpoints and reproducibility | Immutable during a research run |
| Experiment/telemetry | Generate controlled environments, score predictions, log resources | Isolate evaluator and hidden ground truth from learner |

## 2. Event cycle

1. Receive an observable context and event; identify the current logical step.
2. Obtain relevant graph neighborhoods and ART bindings.
3. Produce and record a predictive distribution before the outcome is revealed.
4. Optionally simulate admissible action alternatives using isolated hypothetical state.
5. If the experiment involves action, select a permitted action under task and intrinsic utility, subject to the kernel.
6. Observe the actual outcome; map it to valid graph evidence.
7. Calculate prediction error and update eligible parameters using declared attribution.
8. Propose bounded structural changes when justified; validate them prospectively.
9. Update memory and metacognitive summaries; preserve telemetry.
10. Commit consistent observed state and knowledge changes or reject invalid changes.

In passive prediction experiments, actions and planning may be absent. In interactive experiments distinguish the event that initiates cognition from the chosen action and its resulting observation.

## 3. Memory

The graph and ART network are the long-lived foundation of knowledge. Three functional modalities coexist:

- **Operational:** temporary active bindings, relevant neighborhoods, outstanding hypotheses, short simulation state and bounded working context.
- **Episodic:** selected observed experiences with event, before/after evidence, relevant context, prediction, outcome, provenance and order. Raw retention may be bounded; deletion policy must preserve required audit evidence.
- **Structural:** consolidated relational patterns, ART templates, parameters, and evidence references representing reusable knowledge.

Persist enough state to resume learning consistently, including model state, relevant evidence, scheduler and random-generator state where applicable. A persistence/resume test must distinguish knowledge retention from reinitialization or replay of hidden evaluation answers.

Predictions may be cached with explicit status and invalidation. Activation decay is not proof that knowledge is obsolete. Rare but useful ARTs should not be pruned solely for low frequency.

## 4. Hypothetical state isolation

A simulated world starts from a snapshot or isolated representation of observed knowledge, applies proposed ART edit outcomes, and may branch. It has its own transient resources and provenance labels. It cannot mark observations as confirmed, write empirical training evidence, execute external actions or overwrite the observed state. Evaluation may compare predicted outcomes to actual subsequent observations.

## 5. Metacognitive regulation

MCR should observe measurable signals (prediction error, calibration, uncertainty, contradiction, coverage, resource use and retention). It may request additional permitted observations, choose among approved learning/activation strategies, propose a bounded adaptation, or abstain when the model lacks support. MCR must not have privileged access to hidden evaluation labels.

The integrity kernel is not an adaptive ART strategy. It enforces runtime limits, integrity checks, action boundaries, versioning and rollback during the run. Changes to the kernel require normal reviewed development, not autonomous cognitive adaptation.

## 6. Implementation independence

The architecture allows multiple candidate representations, matchers, learning algorithms, hardware and storage mechanisms. No language, binary/ternary representation, persistence engine, database, service topology or dependency framework is canonical yet. The first implemented representation should be small, observable and suitable for the E01 controlled experiment.
