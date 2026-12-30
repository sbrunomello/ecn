# Partial delivery · E01 v2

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
