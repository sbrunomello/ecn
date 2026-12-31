# Goal 02 evidence

**Pilot complete.** See the [four-world report](PILOT.md), [terminal ledger](pilot/executions.jsonl), [pilot results](pilot-results.json) and [projections](pilot/projections.json). The development record below preserves the earlier checks and failures. Conformance fixtures are synthetic. The owner approved the Windows host and the shared-disk pilot on 2026-12-30. The [storage decision](../../specs/goal-02/PILOT_STORAGE.md) governs the four-world run.

## Timeline

1. Fetched main, verified merged PR #1 at 3b50751abd39f86b5f556093f80fb6752c110bfb and created the requested branch. Reviewed canonical documents, Goal 01 SDD and evidence.
2. Surveyed Windows 10 Pro build 19045. Eight logical CPUs, 17,137,115,136 installed bytes and 8,288,096 KiB available at inspection. NTFS D: reported 331,148,857,344 free bytes and C: 33,510,260,736. No WSL distribution installed. No approved independent archive pair or verified sandbox. Requested a decision before pilot.
3. Set the [specification](../../specs/goal-02/SPEC.md), [plan](../../specs/goal-02/IMPLEMENTATION_PLAN.md), [tasks](../../specs/goal-02/TASKS.md) and [traceability](../../specs/goal-02/TRACEABILITY.md).
4. Implemented the graph, learning, process and control fixtures in 91211a7. Added independent analysis, smoke traces, evidence checks and budget arithmetic.
5. Recorded the [partial report](REPORT.md), [development environment](environment.lock), [reproduction commands and hashes](REPRODUCTION.md) and [conformance data](conformance.json). Both experimental launch commands stopped before manifest access.
6. Added supervised phase workers, verified recovery, locality, archive chunks and offline replay in 6d3c2c1. The expanded suite passed 43 tests in 54.331 seconds. Ruff and wheel build passed. The separate [operational preflight](PREFLIGHT.md) failed the synthetic private read test. [Planned jobs](executions.jsonl) remain unstarted.
7. Generated development-only [paired losses](figures/paired.png), [B4 and resource comparison](figures/cost.png) and [chart inputs](figures/chart-data.json). Repeated rendering produced identical paired PNG bytes. The [plotting lock](plot.lock) is separate from the learner.
8. Verified the [process summary](process-summary.json), [storage manifest](process-storage.json), [ECN history](figures/history/timeline.png), [binding example](figures/history/binding.png) and [chronological inputs](figures/history/timeline.json). The first archive invocation failed on shell quoting before execution. The corrected run restored all 40 files.
9. Implemented the Windows AppContainer test, operational manifest, serial matrix, archive replay and measured [capacity proposal](CAPACITY.md). Tested the [restricted worker](restricted-conformance.json), [eleven methods](restricted-methods.json) and [six locality cells](locality-conformance.json). The [preflight](PREFLIGHT.md) records the earlier failures and current owner gate.
10. The expanded suite passed 56 tests in 66.307 seconds with ResourceWarning treated as an error. The pilot gate stopped at the absent operational manifest. The public data SHA-256 values are recorded in [checksums](checksums.txt).

11. Verified the [host probe](host-conformance.json), [independent review](review-conformance.json), [locality figure](figures/locality.png) and [chart inputs](figures/locality.json). The review covers all eleven development methods and the B4 selection replay. The [report](REPORT.md) describes recovery tests and the remaining limits.

12. All 74 tests passed in 162.269 seconds with ResourceWarning treated as an error. Ruff and the offline wheel build passed. The [test log](tests.txt) and [environment](environment.lock) identify the checks and build.

13. Recorded the [D: host survey](d-preflight.json), [full-schedule public ECN measurements](d-ecn.json) and [storage decision](../../specs/goal-02/PILOT_STORAGE.md). The two copies share a physical disk. The restricted seed table, raw data, checkpoints and archives stay on D:. Only public commitments, small summaries and derived evidence belong in Git.

14. Verified [B4](d-b4.json) and published the [pilot build](pilot-build.json), [admission survey](pilot-admission.json) and [SHA-256 commitment](pilot-commitment.sha256) before constructing any pilot world. The private table contains the four pilot masters in draw order. The archived copy is accessible only to the evaluator and authorized custodians.

15. The evaluator started the serial pilot with run ID `e01-1c2958fd08454f62b59c7cf80eaba610`. The two archive directories use that same ID. The [planned ledger](executions.jsonl) is the pre-run template. The terminal ledger supersedes it when the coordinator finishes.

16. Completed all 92 jobs, 96 logical rows and the offline review. The [final preflight](pilot/preflight.json), [progress record](pilot/progress.jsonl), [terminal ledger](pilot/executions.jsonl), [summary](pilot/summary.json), [paired review](pilot/analysis.json) and [projection](pilot/projections.json) are public. Verified 29,809 stored public entries in each replica against [the inventory commitment](pilot/inventory.sha256). Regenerated all eleven PNGs and six chart inputs from the verified records. The [pilot report](PILOT.md) explains the results and limits.

17. The [final suite](tests-final.txt) passed 76 tests in 195.435 seconds on the registered code. Ruff passed on the runtime, tests and public summary script. All 30 pinned source digests matched.
