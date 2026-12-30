# Decision log and open questions

All E01 choices below are proposals within the approved [Theory v1.0](../../docs/THEORY.md). No incompatible canonical principles were found in the ten baseline files. The tensions below require explicit operational interpretations.

| Issue in baseline | Proposed resolution for E01 | Rejected or deferred alternative and consequence |
| --- | --- | --- |
| D01 · Dynamic graph vs unspecified grounding | Stable episode-local tokens, directed relation, known type and mutable bit. A stimulus binds two distinct roles. | Recovering latent identity introduces a second learning problem. Complete local observability narrows external validity. |
| D02 · Unknown is required but canonical next-state probability sums over real edits | Expand each expert's catch-all uniformly over remaining valid labels before combining and scoring. Keep empty change explicit. | Scoring a broad “unknown” bucket directly would reward predictors for hiding uncertainty about concrete outcomes. |
| D03 · Concurrent ARTs can imply incompatible edits | Mixture over exclusive alternatives, fractional responsibility. Events are externally ordered. | Independent firing can create invalid composite edits. Winner-takes-all discards alternative evidence. Mixture weights remain an empirical choice. |
| D04 · Locality hypothesis vs feasibility | Bind event roles only and count entire indexing, matching and selection cost. | Deep propagation, service decomposition and full graph inference add work outside the one-step question. A2 retains the global reference. |
| D05 · Discovery fit vs consolidation | Rank bounded candidates on fit evidence, then score one challenger against a fixed predecessor on a new block with protected opcode strata. | Training gain alone confounds selection with evidence. A3 measures the consequence of bypassing prospective checks. |
| D06 · Description length unspecified | Charge two bits-equivalent per unit of structural complexity. | Exact MDL requires a model code; design exposes a tunable surrogate and excludes MDL optimality claims. |
| D07 · Frozen evaluation vs tracking a changing world | Update observable graph and journal in frozen mode, preserve learned-state digest. Restore independent checkpoint before adaptive run. | Freezing the observed graph would change the task. Mixing adaptive and frozen losses would obscure use of feedback. |
| D08 · Hidden rules vs public admissible outcomes | Expose a symmetrically defined edit alphabet and generic role features to every method. Sample condition-to-edit mappings privately per world. | Task-specific initialization, rule IDs, or features encoding whether a guard fired would answer the benchmark. Audit methods and canaries. |
| D09 · Independent evaluation vs reusable dynamics | Fresh group-disjoint entity tokens and episodes within each world, new private rule worlds across replicates. | New rule tables only at test time would confound H01 with regime adaptation. |
| D10 · Canonical protocol requests pilot-informed margins but Stage 01 requires concrete thresholds | Propose explicit margins and sample size now, allow versioned changes on separate pilots, lock before confirmatory access. | Retrospective tuning and optional stopping invalidate the stated inference. |
| D11 · Implementation fit | Owner approved CPython 3.14 for the initial reference on 2026-12-30, with a one-point decision margin over Rust. | Reconsider after a measured bottleneck. [ADR and sensitivity analysis](../../specs/goal-01/TECHNOLOGY_DECISION.md). |
| D12 · Grammar-matched comparison | B4 fits a fixed bank of all public single-feature partitions and unconditional heads. The five paired contrasts use the ninth order statistic. | Discovery and superiority have separate decisions. Omitting B4 would leave grammar alignment uncontrolled. |
| D13 · Global resource authorization | Count all main jobs, diagnostic replays and shared archival work. Require pilot projections and a signed global budget before confirmation. | A per-job cap alone cannot reserve enough compute or two recoverable evidence copies. |

## Review decisions requested from the owner

| ID | Open decision | When it matters |
| --- | --- | --- |
| O1 | Approve, revise or reject proposed schema, mixture/weights, credit, grammar, gates and budget profile. | Before assigning implementation. Proposals remain versioned E01 choices. |
| O2 | Pin the approved CPython 3.14 patch build and select packaging tools, pilot host and OS enforcement mechanism. | Before Stage 02. Confirm resource feasibility in pilot. |
| O3 | Review pilot distributions and both projections, approve the global budget, archive destinations/retention and preregistration v2 or a versioned revision. Name custodian and determine seed-release timing. | Before generating or unsealing confirmation for evaluation. |
| O4 | License, long-term storage engine, hardware targets beyond pilot and future numerical encodings. | Unsettled project choices. Flat versioned evidence records suffice for this design. |
| O5 | Decide whether later work should broaden observation, multi-edit semantics, composition, simulation or MCR. | Separate roadmap gates after relevant evidence. |

## Open scientific questions

Can this grammar distinguish transferable transformations from coincidental correlations on new entities? Can a compact contextual table or fixed linear model match it? Does weighted mixing dilute a correct rare expert? Does the prospective gate block useful low-frequency rules? How often does the fixed-capacity, chronological proposal policy suppress later candidates? Does maintaining the index save total time after selection and logging? The [protocol](../../specs/goal-01/E01_PROTOCOL.md) specifies measurements and null outcomes for these questions. H02–H06 and claims of general intelligence remain outside the H01 inference.
