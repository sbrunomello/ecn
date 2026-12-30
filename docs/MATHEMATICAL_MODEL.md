# Mathematical model

Status: formalization v1.0; mathematical candidates are provisional until validated. This document defines interfaces and measurable quantities, not the final algorithm.

## 1. State and observations

Let the observed cognitive representation at logical step $t$ be a finite attributed graph

$$
G_t=(V_t,E_t,X_t).
$$

$V_t$ is the set of identifiable entities, $E_t$ the set of typed or otherwise identifiable relations, and $X_t$ the associated attributes. Edges and attributes may change. Discrete IDs and structural relations coexist with continuous learned parameters. A graph may represent partial observations rather than the true hidden environment.

An event $u_t$ denotes an observable stimulus or a permitted action with its input payload and logical ordering. A declared observation interface maps received records to graph evidence. It must not expose hidden environment rules or the next state before prediction.

Define a graph edit $\delta$ as a finite, validated set of admissible changes (including a no-change outcome). Write application as $G \oplus \delta$. A candidate edit that violates the graph schema is invalid; simultaneous/conflicting edits require deterministic resolution or a declared joint outcome model.

## 2. Adaptive Relational Transition

The canonical unit is

$$
\tau_i=(C_i,U_i,\Delta_i,\theta_i),
$$

where $C_i$ is a local context pattern, $U_i$ an event compatibility pattern, $\Delta_i$ a support of admissible local edits, and $\theta_i$ adaptable parameters. A binding $\phi$ maps variables in an ART template to concrete entities in the current graph. Eligibility means that the context and event match for that binding.

Given a matching context/event and binding, an ART proposes an edit distribution:

$$
p_i(\delta\mid C_i[\phi],u_t;\theta_i), \qquad
\delta\in\Delta_i,\qquad \sum_{\delta\in\Delta_i}p_i(\delta\mid\cdot)=1.
$$

The sum assumes a finite discrete candidate edit support; a later continuous outcome model must define its probability measure and scoring. The support must account for no change and unseen/unknown outcomes (e.g., a declared fallback category) rather than assigning unjustified certainty.

The network-level predictive transition is

$$
P(G_{t+1}\mid G_t,u_t;\mathcal T_t)
=\sum_{\delta:G_t\oplus\delta=G_{t+1}}
P(\delta\mid G_t,u_t;\mathcal T_t),
$$

where $\mathcal T_t$ is the active set of ART templates. The distribution on edits is supplied by a declared matching and combination procedure. Overlapping ARTs are not assumed independent; normalization and conflict handling are required. The exact combination rule is an open algorithmic decision.

## 3. Local event processing

Let $A_t(u_t,G_t)$ be a set of eligible ART bindings obtained by event/context matching, possibly expanded through bounded propagation. A runtime budget $B$ constrains matches, firings, depth, memory and/or time:

$$
A_t\subseteq\{(i,\phi): (C_i,U_i)[\phi]\text{ match }(G_t,u_t)\},
\qquad \operatorname{cost}(A_t)\le B.
$$

This expression describes eligibility at a fixed graph state. During a rollout or other hypothetical propagation, re-evaluate eligibility against the current hypothetical graph after each edit, sharing the finite total budget. In observed-state processing, only confirmed observations may change the observed graph. Terminate at a declared budget or stable condition. This property is a design target, not a complexity guarantee. Measure indexing, invalidation, matching, propagation, synchronization and structural maintenance, not only ART firings.

## 4. Predictive learning

For an observed, representable local edit $\delta_t^{obs}$, a candidate loss is negative log likelihood:

$$
\mathcal L_i(t)=-\log p_i(\delta_t^{obs}\mid C_i[\phi],u_t;\theta_i).
$$

Predictions must be recorded before observing the outcome. Unknown outcomes require a defined fallback probability and evidence policy. Credit assignment when multiple ARTs contributed is an explicit open question; do not update each eligible ART as if it independently predicted the observed outcome.

Parameter adaptation may use counts, optimization or another declared learning rule. A simple reference parameterization for finite categorical outcomes uses positive smoothing counts $n_k+\epsilon$, with $\epsilon>0$. This is a possible initial baseline, not a requirement to use only count-based parameters.

## 5. Structural selection

Let $M$ describe ART topology, templates and parameters. Let $D$ be admissible training or online evidence. A proposed two-part description-length criterion is

$$
J(M;D)=L(M)+L(D\mid M).
$$

Both terms must use compatible coding units and a specified encoding; for instance data codelength may use base-2 predictive log loss. If the implementation uses an approximation or penalty instead of codelength, label it a complexity-regularized surrogate, not formal MDL. Determine selection on training or inner-validation evidence and assess candidates on separate, later evaluation data.

Creating, generalizing, splitting, merging or pruning an ART is a structural proposal $M\mapsto M'$. Lower training cost alone is insufficient to consolidate $M'$; evaluate prospective predictive performance, retention, resource budgets and protected behaviors.

## 6. Compositional inference

For an action/event sequence $u_{0:h-1}$, a bounded simulated trajectory consists of

$$
\widetilde G_{k+1}=\widetilde G_k\oplus\widetilde\delta_k,\qquad
\widetilde\delta_k\sim P(\cdot\mid \widetilde G_k,u_k;\mathcal T_t),
$$

starting with $\widetilde G_0=G_t$. The stochastic rollouts or predictive distribution must propagate uncertainty; multiplying marginal confidence values without an independence argument is not valid. Simulated states are separate from empirical evidence. No actual graph edit or learning-observation event may originate solely from simulation.

A composition can become a new template only through the same evidence and structural acceptance process as other ART candidates.

## 7. Motivation and decision utility

For admissible candidate action $a$, the proposed intrinsic utility combines:

$$
J_{int}(a)=\alpha I(a)-\beta R(a)-\gamma C(a),\qquad
\alpha,\beta,\gamma\ge0.
$$

$I$ is expected information gain or an explicitly defined learning-progress estimate; $R$ is expected future predictive error after adaptation, not the instantaneous surprise reward; $C$ is computation or another declared resource cost. Terms require normalization or compatible scales. The weights are provisional and experiment-specific.

For externally defined tasks, include an explicit task utility $U_{task}$, or enforce the task as a constraint. Optimize only over permitted actions, finite budgets and declared task conditions:

$$
a^*\in\operatorname*{argmax}_{a\in\mathcal A_{allowed}}
[U_{task}(a)+J_{int}(a)].
$$

Intrinsic utility must not override hard runtime constraints. Unpredictable noise is not automatically valuable: information gain and learning progress should distinguish reducible from irreducible uncertainty.

## 8. Memory and metacognitive state

The network's long-lived knowledge is $K_t=(G_t,\mathcal T_t,\Theta_t)$, where $\Theta_t$ denotes learned parameters and evidence metadata. Operational activation and episodic evidence are distinct views or associated bounded records, not independent truth sources. Provenance and observation/simulation separation must survive serialization.

A metacognitive state can summarize calibrated uncertainty, prospective prediction error, coverage, contradictions, retention metrics, compute and memory budgets. It may propose a change to eligible strategy parameters or knowledge structure. The proposed change is evaluated against an unchanged checkpoint and must satisfy declared acceptance conditions.

## 9. Unresolved formal questions

- State grounding, identity resolution and pattern-language expressiveness.
- Candidate context generation, variable binding and edit distribution representation.
- Credit assignment, alternative-rule competition and overlapping edits.
- Matching/indexing complexity and bounded propagation semantics.
- Confidence calibration and outcome attribution under partial observability.
- Precise coding scheme, abstraction search, candidate budgets and safe pruning.
- Choice of information-gain estimator, planning algorithm, performance/retention thresholds and meta-update policy.

These are research questions, not permission to hardcode answers. Propose specific choices in the next goal and test them under the experimental protocol.
