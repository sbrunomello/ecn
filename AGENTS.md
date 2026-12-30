# ECN repository instructions

## Canonical authority

Read README.md and all files in docs/ before designing or changing the architecture. The v1.0 specification defines the approved research direction, not validated results. If documents conflict or a requirement is underspecified, record the ambiguity and request a decision rather than inventing a canonical mechanism.

## Scientific invariants

- ARTs (Adaptive Relational Transitions) are the fundamental computational unit.
- Knowledge is represented by a dynamic hybrid relational network: discrete identifiable structure with adaptable continuous parameters.
- Learning must distinguish parameter changes from structural changes; test both.
- Computation should be event-driven and local where possible; measure the actual cost, including matching, indexing and propagation.
- Observations, predictions, hypothetical simulation, and conclusions must stay distinguishable. Do not promote simulated results to empirical evidence.
- The research runtime has an immutable integrity/control kernel during a run. Autonomous changes are confined to declared data structures and approved strategy parameters, within resource budgets and permitted capabilities.
- Do not silently train on evaluation data, seed benchmark-specific solutions, reveal hidden environment state, or hardcode semantic transition rules that the system is expected to discover.
- Do not claim general intelligence, consciousness, causal knowledge, superior efficiency, or autonomous improvement unless supported by the relevant controlled evidence.
- A plausible mechanism is not a validated result. Record failed runs, negative findings, null results, uncertainty, and limitations.

## Development workflow

1. Read the relevant hypothesis, experiment protocol and stage gate.
2. Define the measurable acceptance criteria and test split before running validation.
3. State assumptions, proposed deviations, chosen algorithms, and unresolved decisions.
4. Implement the smallest testable mechanism; preserve prior behavior and avoid speculative complexity.
5. Add deterministic unit tests, integration tests, reproducibility fixtures, and ablation controls as appropriate.
6. Run the applicable tests and experiments; record configuration, seeds, data identity, commit, resources, metrics, and failures.
7. Report observed results versus criteria. Keep raw results and a concise interpretation; never fabricate or omit inconvenient results.
8. Submit changes for review through the repository's agreed branch/PR workflow; do not merge unless requested.

## Boundaries for agents

The repository starts documentation-only. Do not implement code until an implementation goal is explicitly assigned. Do not choose a programming language, binary/ternary encoding, dependency framework, persistent database, license, or hardware target as a settled architectural decision without approval.

Any implementation assumption beyond the canonical specification must be identified as provisional. Document changes to canonical theory with rationale and obtain approval from the project owner. Use English for repository documentation, code identifiers, test names and commit messages.

Do not add external services, network access, unrestricted tool execution, arbitrary code generation or self-modifying kernel behavior without explicit authorization and a separate design review. Experiments must start in bounded simulated environments. A failed adaptive candidate must be safely rejectable; keep a stable checkpoint and evidence for rollback.
