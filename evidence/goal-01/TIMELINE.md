# Design timeline

All work below took place on 2026-12-30 UTC. The sequence records repository work and specification review. Git provides exact commit timestamps.

| Order | SDD stage | Record |
| ---: | --- | --- |
| 1 | Discovery | Cloned the named ECN repository into the empty workspace. Recorded clean baseline and reviewed AGENTS, README and all eight canonical docs in full. See [repository record](artifacts/REPOSITORY.md). |
| 2 | Unresolved decisions | Identified missing identity scope, edit support, competition, credit, selection, isolation and statistical thresholds. [Decision log](DECISION_LOG.md). |
| 3 | Requirements | Defined R01–R07 and the boundary between the H01 claim, implementation acceptance and later hypotheses. [Scope](../../specs/goal-01/SPEC.md). |
| 4 | Alternatives | Compared graph and profiler capabilities for four languages against the E01 workload, and compared mixture, selection and evaluation alternatives. [ADR](../../specs/goal-01/TECHNOLOGY_DECISION.md). |
| 5 | Reference design | Defined the formal profile, evidence-supported update and shadow admission. Documented ownership, messages and five proposed architecture diagrams. |
| 6 | Experiment | Specified a seeded private generator, disjoint episode groups, paired comparators, frozen and adaptive arms, and locality diagnostic. |
| 7 | Acceptance | Fixed proposed loss margins, world-level confidence bounds, structural attribution, engineering invariants and failure policy. |
| 8 | Decomposition | Mapped AC1–AC7 to T00–T12 and stage gates. Added build/test/run contract for the future implementation. |
| 9 | Critical review | Checked normalization, credit, complexity units, sign-test family, schedule arithmetic and seed fixture. Clarified cumulative responsibility, distinguished adaptive background counts from immutable structure and gave persistence its own fixed smoothing. |
| 10 | Evidence | Rendered five SVGs, checked links and Git scope, captured arithmetic checks and decision history. Collected validation and publication metadata in the [final report](FINAL_REPORT.md). |

**Scientific review correction, 2026-12-30.** Starting from draft head `a9db95a`, the owner approved CPython 3.14 and requested a grammar-matched comparator. Protocol v2 adds B4, separates discovery and superiority, recalculates the family error, inventories host capacity and adds the prospective resource/archival gate. No experimental outcomes were accessed.

The original eight-document design revision is `4d1bcb4923f3d252a97d49e1cefaf3a6182c2e17`. The design-and-evidence snapshot was published as ae548c86b3a21213cb23f293509090ab4994bd2f. Draft review #1 opened at 13:45:11 UTC targeting main. Subsequent evidence revisions can be inspected with `git log --oneline --reverse b6699a8..HEAD`.
