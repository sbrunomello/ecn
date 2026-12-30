# E01 v2 · Goal 02 storage decision 1

The owner approved the current Windows 10 Pro host and CPython 3.14.6 on 2026-12-30. This decision supersedes the independent-disk requirement for the four-world pilot only. The owner explicitly accepted the shared physical failure risk. A disk failure can destroy both copies, the staging area and private material together.

| Purpose | Directory | Allocation |
| --- | --- | --- |
| Primary evidence | D:\ECN-archive | 16 GiB |
| Secondary evidence | D:\ECN-backup | 16 GiB |
| Staging and temporary work | D:\ECN-staging | 8 GiB |
| Restricted evaluator material | D:\ECN-private | Within the ancillary allowance |

Use D: for ECN workloads by default. The two evidence directories are distinct logical replicas on the same physical disk. Reserve 40 GiB of free space in aggregate, with additional space for the filesystem and unrelated usage. These are application-enforced allocations. Keep 4 GiB of each archive for ancillary work and failure evidence. Charge up to 12 GiB of unique raw job payload and check stored bytes including manifests separately against the same cap. Before each group reserve the full 1 GiB per physical job. Leave outstanding IDs unstarted on a capacity stop.

Refuse path aliases, reparse points, changed disk placement and unexpected volumes. Check actual access, filesystem capacity, timing, SHA-256 integrity and lossless restoration at both locations. Keep the private table in the restricted evaluator directory and restricted archive subdirectories. Keep learner scratch under staging. Verify the AppContainer boundary with synthetic canaries before seed access. Use synchronous Windows write-through for durable journal records, including the prediction and score before feedback. Verify the original and restored bytes separately for each replica.

The approved layout applies to this pilot. All scientific and job limits, the four-world schedule, the commitment, the 92 physical IDs and the confirmation gate remain in force.
