# E01 v2.1 · four-world exploratory pilot

The 92 physical jobs completed across four independently sampled worlds. The 96 logical rows cover 44 main method/world combinations, four renaming runs and 48 locality jobs. A0 shares B1's physical run after the equality check. No job failed or was replaced. The pilot used [build 9ea7d3c](pilot-build.json) and [commitment ce81aa2](pilot-commitment.sha256). The [operational amendment](../../specs/goal-02/PILOT_STORAGE.md) permits both replicas on one physical disk. The scientific protocol and job limits remained in force.

## Predictive performance

Each world provided 8,192 fit, 8,192 inner, 2,048 frozen and 2,048 adaptive events per main method. Frozen loss is the primary outcome. The table reports medians over worlds. The paired column is the median of the four within-world differences, method minus ECN. Lower loss and Brier score are better. See [world results](pilot/summary.json), [paired contrasts and strata](pilot/analysis.json), [quartiles](pilot-results.json) and [plots](pilot/figures/paired.png).

| Method | Frozen bits/event | Paired difference | Accuracy | Brier | Adaptive bits/event |
| --- | ---: | ---: | ---: | ---: | ---: |
| ECN | 0.38564 | 0 | 0.95825 | 0.08726 | 0.38173 |
| B0 | 2.52366 | 2.14277 | 0.54126 | 0.81530 | 2.43656 |
| B1 | 1.75749 | 1.36104 | 0.54126 | 0.64285 | 1.75545 |
| B2 | 0.52876 | 0.13573 | 0.95752 | 0.13351 | 0.51531 |
| B3 | 0.34291 | −0.05055 | 0.95825 | 0.08203 | 0.34640 |
| B4 | 0.33971 | −0.05384 | 0.95825 | 0.08158 | 0.33928 |
| A0 | 1.75749 | 1.36104 | 0.54126 | 0.64285 | 1.75545 |
| A1 | 1.75749 | 1.36104 | 0.54126 | 0.64285 | 1.75545 |
| A2 | 0.38564 | 0 | 0.95825 | 0.08726 | 0.38173 |
| A3 | 0.43334 | 0.02332 | 0.95752 | 0.10929 | 0.39980 |
| A4 | 1.74525 | 1.35992 | 0.54126 | 0.63596 | 1.74281 |

| World | ECN | B4 | B4 − ECN | Active ARTs | Matched frozen events | First fit block below 1 bit/event | Shuffled loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0.39883 | 0.35114 | −0.04769 | 8 | 937 | 6 | 3.45585 |
| 1 | 0.37244 | 0.32828 | −0.04416 | 8 | 742 | 5 | 2.85838 |
| 2 | 0.36295 | 0.30296 | −0.05999 | 8 | 855 | 5 | 2.98803 |
| 3 | 0.42996 | 0.36040 | −0.06956 | 9 | 1,230 | 6 | 3.39332 |

ECN improved over B0, B1, B2, A0, A1 and A4 in every world. B3 and B4 had lower losses in all four worlds. ECN, B3 and B4 had the same median top-1 accuracy. The loss differences reflect the probability assigned to observed edits. A3 had lower loss in world 2 and higher loss elsewhere. The frozen and adaptive streams used disjoint episodes. Their differences are descriptive.

The grammar-matched B4 bank can select separate heads for both feature polarities. The ECN mixture keeps background mass alongside the selected ARTs. In the example below, the ART contributed 0.91289 of the 0.91436 probability of the observed edit. This illustrates one potential source of the gap. The pilot cannot isolate its contribution to the whole comparison. The protocol requires 32 new worlds to evaluate H01.

## Discovery and new bindings

ECN started with zero target ARTs. The independent review linked all 33 final active ARTs to actual fit discrepancies. Each matched at least 60 frozen events on distinct new ordered pairs. The first 256-event fit block below one bit per event occurred at block 5 or 6. The four offline label shuffles raised loss in every world. The [lineage and contributions](pilot/analysis.json) retain the event identifiers and pair counts.

In [world 0](pilot/figures/0/timeline.json), fit episode `101d8433f8ab2a35742dd22055819f68`, step 22, opcode 5, the learner assigned 0.08889 to deleting the reverse edge. The observed deletion generated key `[5,4,0,4]`, which matches the opcode when the forward edge is absent. The candidate passed the third inner block with 24 matches and 67.0728 bits of gross gain. The four-bit penalty left 0.24638 bits/event of gain. In frozen episode `d1d94d94f50d2519f2bda83a11d07349`, step 2, a new pair activated it. The forecast assigned 0.91436 before the reverse edge was deleted. This ART matched 200 frozen events on 199 distinct new pairs. The [before/after graph](pilot/figures/0/binding.png) and [timeline](pilot/figures/0/timeline.png) use the actual public records.

| World | Learning and topology | Binding | Chronological input |
| --- | --- | --- | --- |
| 0 | [Timeline](pilot/figures/0/timeline.png) | [Graph](pilot/figures/0/binding.png) | [Data](pilot/figures/0/timeline.json) |
| 1 | [Timeline](pilot/figures/1/timeline.png) | [Graph](pilot/figures/1/binding.png) | [Data](pilot/figures/1/timeline.json) |
| 2 | [Timeline](pilot/figures/2/timeline.png) | [Graph](pilot/figures/2/binding.png) | [Data](pilot/figures/2/timeline.json) |
| 3 | [Timeline](pilot/figures/3/timeline.png) | [Graph](pilot/figures/3/binding.png) | [Data](pilot/figures/3/timeline.json) |

## Controls and resource use

The four renaming replays preserved public records and selection histories under the token bijection. A2 and ECN had identical public traces in each main phase. All 24 locality pairs produced identical public bytes and loss across 512 events per variant. At 128 vertices and density 1/4, indexed execution counted 4,096 graph reads per world and scanning counted 4,281,844 to 4,312,468. Indexed elapsed time ranged from 29.53 to 31.25 seconds and scan time from 32.28 to 34.49 seconds. These timings include process setup, transport, logging, archive costs and an equal share of joint overhead. The [locality data](pilot/figures/locality.json) and [figure](pilot/figures/locality.png) cover every cell. The diagnostic alone cannot establish a general efficiency claim.

The [terminal ledger](pilot/executions.jsonl) records 13,340.32 elapsed seconds, 3,801.53 learner CPU seconds and 4,044.48 supervisor CPU seconds for physical jobs. Maximum learner wall time was 243.17 seconds. Maximum job elapsed time was 341.66 seconds. Peak RSS was 24,547,328 bytes for a learner and 139,112,448 bytes for the supervisor. Jobs produced 4,135,509,333 unique raw bytes. Compressed payload and manifests occupied 1,024,399,230 bytes per replica. Median ECN job elapsed time was 308.64 seconds, compared with 258.95 seconds for B4. See [cost comparison](pilot/figures/cost.png).

The [projections](pilot/projections.json) add measured pilot work, 32 times the sum of the ten method means and remaining common work. The stress scenario uses per-method maxima and 25% headroom on all remaining work. The common-work assumption scales the measured offline pass by eight. The estimates include the past pilot. They exclude idle time, filesystem overhead and further independent checks. The offline pass took 1,994.96 elapsed seconds. The projected totals are estimates for planning only.

| Quantity | Pilot including offline pass | Central | Stress |
| --- | ---: | ---: | ---: |
| Core-hours | 2.55 | 19.41 | 24.13 |
| Serial elapsed hours | 4.26 | 32.86 | 40.63 |
| Unique raw GB | 4.14 | 31.23 | 38.62 |
| Stored GB per replica | 1.03 | 7.68 | 9.59 |
| Stored GB across both replicas | 2.06 | 15.35 | 19.19 |

The projections fit the protocol's outer ceilings. With 8 GiB staging, projected simultaneous occupancy is approximately 23.94 GB central and 27.78 GB stress, before filesystem overhead. This uses the projected retained copies and the full staging allowance. The owner approved the present allocation for the pilot only. A future confirmation requires its own budget and freeze.

## Evidence and limits

The evaluator reconstructed the public scores and checked split fingerprints and checkpoint cursors. The independent B4 audit verified 2,304 selections per world. Both archive directories passed readback and lossless decoding. The [inventory digest](pilot/inventory.sha256) binds 29,809 public entries per replica. The final public inventory contains 1,028,338,747 bytes per replica before its own inventory file. The program's earlier storage projection excludes later metadata. The private seed tables separately matched the registered commitment. The evaluator enforced the allocations through combined free-space and job checks. The project directories grant access to the current user, SYSTEM and local administrators.

The replica directories share disk 1. A disk failure could destroy both copies. The [final survey](pilot/preflight.json) omits the machine name in Git. The full survey, restricted table, journals, per-event work, snapshots and manifests remain on D:. All eleven figures and six input files regenerated byte-for-byte. See [reproduction](REPRODUCTION.md) and [development failures](REPORT.md). The results support further testing of structural discovery. They provide no confirmatory decision.
