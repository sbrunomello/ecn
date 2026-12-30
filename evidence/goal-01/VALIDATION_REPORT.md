# Validation report · design artifacts

**Scope** Documentation integrity, proposed equations and protocol arithmetic. The design has no runtime build, unit-test suite or E01 observations. Future conformance tests are specified in [AC1–AC7](../../specs/goal-01/IMPLEMENTATION_PLAN.md).

| Check | Command or procedure | Observed result |
| --- | --- | --- |
| Authority and inventory | Compare the clean main tree to the [initial inventory](artifacts/REPOSITORY.md); inspect the requirements ledger | Two root files and eight canonical documents reviewed. H01–H06 mapped. |
| Deliverables and links | Run the [verification block](artifacts/VERIFICATION.md) against the full checkout | 99 local Markdown links passed across 25 documents, including all eight SDD documents and five evidence reports. |
| Web citations | GET with redirects for four canonical arXiv links and nine ADR sources | All 13 returned HTTP 200 on 2026-12-30. This verifies reachability. Technical comparison uses documented capabilities, with performance explicitly left for pilot measurement. |
| Five Mermaid diagrams | Extract each source from ARCHITECTURE.md and render with Mermaid CLI 11.12.0 and Chromium, then parse the SVG XML | Five successful renders and five positive viewports. Sources and exports are indexed in the [evidence catalog](README.md). |
| Independent arithmetic | Fraction arithmetic, binomial enumeration, seed decoding and weighted decision sums | Concrete probabilities 23/75 and 29/225. Credit 3/23 and 20/23. Penalized gate gain 0.015625. Five-way Bonferroni gives 0.01 per contrast. The ninth-order exact tail is 0.0035001833457499743. The tenth exceeds the allowance. ADR totals 26, 25, 24, 18. |
| Protocol audit | Trace a fresh world, both checkpoint clones, the candidate data paths and the primary scorer | 8,192 fit and 8,192 inner events per world, 2,048 each in separate frozen/adaptive groups. Inner scores may select one challenger; only fit observations initialize/update parameters. |
| Repository scope | Inspect diff from baseline and run Git whitespace and canonical-file checks | Twenty added files in specs/goal-01 and evidence/goal-01. Both the baseline-wide and staged whitespace checks passed. Canonical files match the baseline. |

## Scientific review verification · protocol v2

| Check | Result |
| --- | --- |
| B4 selection and grammar | Exact marginal arithmetic on the worked fixture evaluated four unconditional and 96 split models. The unique winner was feature 0 with heads (1,2). The 520 integer counters are sufficient. No identity key or hidden rule input enters the selector. |
| Data access and phase review | Traced the same public stimulus, forecast barrier and feedback permissions for B4 and ECN. B4 learns counts after confirmed fit labels and selects at fit episode ends. Its inner/frozen counts and selectors stay fixed. Runtime enforcement and negative-access tests belong to Stage 02. |
| Decision and tie boundary | Exact enumeration confirmed that 24 of 32 strict wins pass the adjusted sign gate, while 23 plus a tie do not. Discovery lineage and A0/A1 attribution have a separate report field. |
| Work and storage reconciliation | 396 logical main cells, 360 physical main runs, 48 micro jobs and four renaming replays. One-pass outer ceilings of 436 core-hours, 416 GiB unique payload and 840 GiB total peak reservation. Pilot projections and archive availability await measurements. |
| Archive and figure review | Followed a prediction through its manifest, decoded digest, paired B4 result and reproducible chart specification. Rerendered all five Mermaid sources and refreshed the isolation figure with the trusted archive and restricted method boundary. |

## Critical self-review

- **Comparable support.** Different ARTs have different explicit outcome buckets. Expanding residual uncertainty over the same five concrete outcomes gives one scoring denominator across methods. A valid unseen edit receives finite loss.
- **Structural attribution.** A good fitted distribution alone cannot demonstrate discovery. Discovery requires lineage, independent frozen predictions and A0/A1 attribution. Five paired primary contrasts support a separate comparative claim. Protected-opcode retention checks may run out of support and reject all proposals. Such an outcome remains reportable.
- **Adaptive feedback.** Frozen evaluation permits graph updates after scoring. Its learning digest is read-only. The adaptive arm starts from a separate clone and has four epochs with declared permissions.
- **Statistical unit.** The confidence calculation uses independent hidden-rule worlds. The ten-percent noise hedge in B0 is a prespecified comparator parameter. The sign bound and the engineering margin are independent of any observed result.
- **Limits.** The model assumes complete observations, one relation, distinct endpoints, a finite alphabet and no hidden causes at the interface. The complexity penalty is a surrogate. Numerical portability, sandbox enforcement, compute ceilings and scientific sensitivity require implementation fixtures and pilot evidence.

No measured ECN accuracy, learned transformations, cost advantages or theory validation can be inferred from these checks.
