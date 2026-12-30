# ECN Theory Specification v1.0

Status: proposed research framework; not empirically validated. Date: 2026-12-30.

## 1. Central hypothesis

Cognitive capabilities may emerge from a dynamic network of reusable, context-conditioned relational state transformations that learns from experience, modifies its own knowledge structure, and processes relevant changes without necessarily recomputing its entire representation.

The theoretical question is whether this organization produces useful adaptation, compositional generalization, prediction, planning, and incremental efficiency under finite resources. Success requires controlled experimentation; the hypothesis can be rejected.

## 2. Operational definition of intelligence

For ECN research, intelligence is not a presumed mental substance or a scalar property of a graph. It is a set of measurable capacities: acquiring predictive knowledge from experience, reusing it in previously unseen contexts, adapting to change while retaining useful prior knowledge, and using it to make effective decisions within constraints. Different experiments measure different capacities. No single metric demonstrates all of them.

Emergence denotes a system-level capability that is not supplied as a task-specific solution and can be attributed to interactions among simpler mechanisms using controlled tests and ablations. Complexity alone is insufficient evidence.

## 3. Canonical commitments

1. **Relational:** identifiable representations and relations jointly encode knowledge.
2. **Transformation-centered:** ARTs encode learned context-conditioned distributions over state changes.
3. **Hybrid:** graph topology and structural identities are discrete; probability, relevance and other adaptive parameters may be continuous. The theory does not prescribe a specific numerical encoding.
4. **Incremental and localized:** events should trigger relevant computations; global work is permitted when required and must be counted.
5. **Plastic:** knowledge may be created, consolidated, generalized, combined, revised, or removed through evidence.
6. **Integrated memory:** the network and its evidence constitute cognitive memory. A storage backend is not a separate source of truth.
7. **Predictive and compositional:** reasoning involves evaluating and composing learned transitions.
8. **Metacognitive:** the system may assess uncertainty, contradiction, retention and its own learning strategy performance.
9. **Autonomously adaptive:** within declared bounds, the system may modify its knowledge and eligible learning strategies without direct human intervention in every cycle.
10. **Empirical:** hypotheses, algorithms, evidence and claims remain separate.

## 4. Proposed research contribution

The contribution under investigation is the integration of adaptive relational transitions as first-class learnable units with local inference, evidence-supported structural plasticity, abstraction by composition and bounded metacognitive regulation.

The novelty of the integration and any performance advantage are not assumed. ECN must be compared with appropriate existing alternatives and with simplified versions of itself.

## 5. Priors and grounding

ECN cannot learn from an entirely unspecified input universe: an observation interface, identity/equality rules, admissible actions, update semantics and resource bounds are unavoidable computational priors. Early experiments may expose entity IDs, attributes and relations in a domain-neutral format, but not the hidden transformation rules or evaluation answers. Such interfaces and their supplied information must be declared.

Learning regularities from observations does not establish causal relations. Causal claims require appropriately controlled intervention data and evaluation. The initial theory concerns predictive relational transformations; intervention-conditioned models may be evaluated separately.

## 6. Related work (initial orientation)

The following work establishes important adjacent ideas, so ECN must not present these ingredients as individually novel:

- Rossi et al. (2020), [Temporal Graph Networks for Deep Learning on Dynamic Graphs](https://arxiv.org/abs/2006.10637): temporal event representations, memory and graph operators.
- Grattarola, Livi and Alippi (2021), [Learning Graph Cellular Automata](https://arxiv.org/abs/2110.14237): learning local transition rules over arbitrary graph topologies.
- Schutz, Hawes and Darvariu (2026), [Beyond Static Graph World Models: Learning Stochastic Latent Dynamics over Evolving Topologies](https://arxiv.org/abs/2609.28670): relational state dynamics over changing graphs in stochastic environments.
- Grünwald (2004), [A Tutorial Introduction to the Minimum Description Length Principle](https://arxiv.org/abs/math/0406077): model selection by coding cost, motivating the proposed structure/fit trade-off.

This is an initial, non-exhaustive orientation, not a systematic literature review or proof of novelty. Further research should cover continual learning, probabilistic relational models, compositional world models, active learning, cognitive architectures and computational planning.

## 7. Non-goals and limitations

- No claim of consciousness, sentience, emotions, biological equivalence, AGI or personhood.
- No requirement to reproduce transformer language models, simulate a brain or outperform an LLM in the first experiments.
- No claim that a binary/ternary runtime is intrinsically more intelligent or efficient.
- No unlimited autonomous self-modification, unrestricted external action or unbounded resource consumption.
- No guarantee of sublinear computation: matching, graph updates, activation cascades and memory growth may negate locality gains.

The approved theory provides direction. Specific mechanisms in the mathematical model, learning document and protocol remain candidates to test and refine, not established facts.
