# Development record · E01 v2

The [E01 v2.1 pilot report](PILOT.md) supersedes this historical development record. Pilot results are separate from the conformance examples below.

## Conformance only

The reference started with zero target ARTs. At fit episode e9b55ef14b17e70c9e3dacd7d52a5c43 step 9, opcode 5 bound actor f09d72c7630e14e4f9f937b27278771e and target 73ef9ced04060f2dbd62ccda99ff353d. The model assigned 0.214286 probability to label 4. The observation inserted the reverse edge. This discrepancy originated key (5,5,0,4), which matches opcode 5 when the reverse edge is absent. Initialization recorded 21 named edits, zero empty and zero other outcomes. The penalized fit gain was 32.8099 bits. On 256 fresh inner events the candidate matched 26 times. Gross gain was 45.5742 bits with no opcode regression. The gain after the four-bit penalty was 0.1624 bits/event. The gate admitted the ART.

At frozen episode 4cd021cbfa3930cc7d83a80e36554ac5 step 26, the new pair 95f86b5c5c39bafcd68378e75185bd93 and 0bd496d055dca556ce01654ca48f1774 activated that ART. It assigned 0.878071 to label 4 before the reverse edge appeared. This is one matching held-out event in the fixture. The protocol requires four matches for lineage coverage within each qualifying world.

| Method | Frozen bits/event | Accuracy | Active ARTs |
| --- | ---: | ---: | ---: |
| ECN | 1.7294 | 0.5000 | 1 |
| B0 | 2.8985 | 0.4688 | 0 |
| B1 | 1.7841 | 0.4688 | 0 |
| B2 | 1.7151 | 0.7500 | 0 |
| B3 | 0.9558 | 1.0000 | 0 |
| B4 | 0.3555 | 1.0000 | 0 |
| A0 | 1.7841 | 0.4688 | 0 |
| A1 | 1.7841 | 0.4688 | 0 |
| A2 | 1.7294 | 0.5000 | 1 |
| A3 | 1.7294 | 0.5000 | 1 |
| A4 | 2.2641 | 0.4688 | 1 |

B4 had 1.3739 fewer bits/event than ECN on this single 32-event fixture. ECN improved by 0.0547 bits/event over A0 and A1. A0/B1 and A2/ECN trace hashes were identical in every phase. A3 and ECN accepted the same first candidate. The short fixture gives no estimate of between-world variation or H01 support. The [summary](conformance.json) records calibration, model size and times. The ECN training block used 875 proposal attempts, 16,384 fit-row checks and 16,640 rescoring operations. The 12,493-byte checkpoint includes the audit history. The separate local trace run used 2.55 CPU seconds and 2.57 elapsed seconds. These are development measurements with shared memory and no OS sandbox.

## Verification and limitations

25 tests passed in 17.793 seconds. The suite covers graph enumeration, invalid edits, forecast order, a B0 pipe exchange, fractional credit, admission and retirement, freeze, restart, controls, independent scoring, archive corruption, ledger and statistical arithmetic. Initial test-first imports failed before corresponding modules existed. A closed graph was discarded before inspection, corrected by separating closure from the stored snapshot. The fixed ART fixture needed a zero usage counter. The B4 test incorrectly expected a uniform second branch before selection. The token-renaming fixture initially compared raw origin identifiers. Both tests were corrected to match the specification. The first wheel frontend check found no build module. Local pip built the wheel successfully.

AC1–AC7 remain subject to the original full acceptance matrix. Remaining implementation includes hardened process isolation, continuous OS resource enforcement, transactional crash recovery and bounded external audit, two-destination archive enforcement, complete split and seed manifests, full job orchestration, locality diagnostics, complete telemetry, independent paired analysis and figure generation. The current archive test uses two temporary directories on one volume. The pipe test runs with ordinary user permissions. Neither establishes a pilot-ready host.

## Operational stop

Pilot 0/92 jobs attempted. All 44 logical main comparisons and 52 diagnostics remain unstarted. The owner must select an enforcement-capable host and approve independent destinations with 96 GiB each plus 8 GiB staging, or approve a measured plan with hard stops. Verify actual quotas, permissions, restoration, CPU, memory, deadlines and storage before generating pilot seeds. Central and stress projections require completed measurements. Pilot figures and video-ready sequences await the data. Confirmation requires an independent signed budget and a later goal.

## Process increment at 6d3c2c1

The later implementation supports phase workers, a separate learner ZIP, per-episode checkpoints, pending forecast and acknowledged-tail replay, Windows resource checks, locality fixtures, manifest parsing and offline charts. The 43-test suite passed, including two independent renderings with identical paired PNG bytes. The [preflight](PREFLIGHT.md) separately failed the private-file restriction. The job object limits memory and CPU affinity. A separate OS boundary is still required.

The development run in evidence/runs/process-01 used the fixed public seed and a learner package with SHA-256 06ea4bfdea4816cdd3632a5867b946bdd31a1bbb784e9aaa4fbeb09049d615fb. This run started before the graph-read counter and latency reporting changes in 6d3c2c1. Its 33 episodes, 1,056 events and 33 checkpoint records were independently verified. All four public hashes and losses equalled the in-memory fixture. The [process summary](process-summary.json) reports 587.6103 elapsed seconds, 4.265625 evaluator CPU seconds, 2.6875 learner CPU seconds and a peak learner RSS of 15,798,272 bytes. Durable writes on D: dominated the elapsed time.

The [storage manifest](process-storage.json) covers 40 files, 2,549,319 raw bytes and 341,276 encoded bytes per copy. Two temporary directories on C: produced byte-identical restored files. Both directories shared the same device and were temporary. The [activation sequence](figures/history/timeline.json) preserves the new binding at frozen step 26. These measurements are specific to the development fixture.

## Restricted process and program increment

The Windows AppContainer development run denied the synthetic private-file read and verified the child token and zero capabilities. All eleven methods ran independently on the fixed public seed. Each completed 1,056 events. All 44 phase digests and losses matched the earlier conformance results. A0/B1 and A2/ECN produced identical trace bytes. Peak learner RSS across the methods was 24,674,304 bytes. The [restricted ECN run](restricted-conformance.json) used 26.94 elapsed seconds on temporary C: storage. Its two local copies restored 2,551,170 original bytes from 342,111 encoded bytes per copy. See the [method data](restricted-methods.json).

The [locality fixture](locality-conformance.json) used the trained public ECN checkpoint and 16 episodes per cell. All six pairs of 512-event journals matched exactly. The local implementation counted 4,096 graph reads per cell. The scan counted 40,136, 83,482, 333,692, 1,100,162, 1,186,834 and 4,282,074 respectively in protocol order. At 128 vertices and density 1/4, local execution took 17.51 seconds and scan execution 16.64 seconds. This run includes worker startup and durable logging. The observed read reduction did not translate into a measured time advantage in that cell.

The pilot coordinator now schedules the 92 physical IDs, checks complete input and selection parity, archives and restores both copies, records failed prefixes, and builds derived outputs after an independent audit. The matrix was tested with simulated callbacks. The full production matrix, postprocessing and final host-specific preflight have yet to run. The [capacity proposal](CAPACITY.md) is pending owner review. No private seeds have been drawn.

## Recovery and independent review

The recovery fixtures exercised four replay boundaries, including the adaptive fork, process death around checkpoint promotion and a worker killed after an empty edit. The auditor reconstructs split fingerprints, checkpoint cursors and entity sets from public records. Tests reject forged splits, inconsistent cursors, invalid wire messages and individual replica corruption. The initial stricter validation exposed twelve test failures. The corrected implementation passed 72 tests, followed by three figure tests including the new locality chart.

The [independent review](review-conformance.json) records per-method archive costs, loss differences, strata, cumulative credit and ART lineage. Both temporary copies of each method were restored. A separate replay verified 128 B4 selections. The first comparison of the in-memory review with stored JSON stopped at A2 because tuple keys had become JSON arrays. Comparing the serialized representations confirmed all prior results. Renaming preserved the public ECN history. The shuffled frozen labels yielded 1.873977 bits per event on this fixture. The [locality plot](figures/locality.png) shows the difference between graph reads and elapsed time for the six cells. These checks cover one short public fixture. Four independent pilot worlds are required for the planned comparisons and projections.

## D: validation before the pilot

The [full-length development run](d-ecn.json) used the fixed public seed for 640 episodes and 20,480 events. It completed in 261.68 seconds before separate review and archive verification, with 234.55 seconds of learner wall time. The two decoded copies reproduced 108,512,785 raw bytes. Each stored 21,162,886 payload bytes and 270,178 manifest bytes. The public audit found 11 active ARTs at the end of training. That test preceded the addition of per-event work records and the change to gzip level 1. Its resource totals apply to the development build only.

The first D: suite passed 75 of 76 tests. Windows returned a sharing violation during test cleanup after the pending-forecast worker exited. The revised shutdown waits for process exit and retries a transient sharing violation only on the test-owned scratch directory. A separate restricted short fixture reproduced all four prior public phase hashes, verified both copies and exercised the full-length history plot. The actual pilot requires four newly drawn masters and the approved operational limits.

The [full B4 development run](d-b4.json) used 331.23 seconds and 81,350,901 bytes of raw evidence. The original offline review read all fit episodes first and failed at inner episode zero. Its count bank already held the 2,048 selections from 256 fit episodes. The checkpoint at that point held 64. The corrected review follows the chronological checkpoint index and verifies all 2,304 selections against exact sequential probabilities. The records were retained and reviewed without rerunning the learner. The first worker ZIP included wall-clock timestamps. A fixed ZIP timestamp produced identical SHA-256 digests across builds separated by more than two seconds.

The [D: suite](tests-d.txt) passed 76 tests in 239.311 seconds after the scratch cleanup fix. All six [audit tests](tests-d-audit.txt) passed with the new interleaved B4 fixture. The offline build and Ruff passed.
