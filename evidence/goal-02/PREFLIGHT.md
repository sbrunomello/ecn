# Operational preflight · 2026-12-30

Development checks for E01 v2. The [planned execution matrix](executions.jsonl) contains 96 logical rows, including four aliases, for 92 physical jobs. All remain unstarted. The pilot and confirmation manifests have not been generated.

## Host survey

Windows 10 Pro build 19045, CPython 3.14.6, eight logical CPUs, 8,996,968 KiB available RAM at the second survey. D: had 331,147,067,392 free bytes, C: 33,291,329,536. This inventory establishes capacity at inspection. No owner-selected archive paths, quotas or reservations are recorded.

The Windows development resource check attached an unnamed job object to the learner before initialization. The process has one allowed logical CPU, a single-process limit and a 512 MiB commit ceiling. The supervisor samples peak RSS separately. A job timeout kills the worker. Ordinary process credentials still allow access to private paths.

## Negative isolation result

The probe created a synthetic file in a private sibling directory and attempted to read one byte from a separate package using the same launch policy. It returned **ALLOWED**, exit 1. This fails AC3. The pilot command ran the probe and stopped before reading the requested manifest. The experiment needs an approved OS identity or sandbox, verified deny-read and network restrictions, supervisor limits and a separate archive restore drill.

## Staging measurement

Twelve sequential 256-byte writes with flush and fsync took 2.18218 seconds on D: under evidence/runs and 0.04423 seconds in the temporary directory on C:. One sample on each volume indicates a large latency difference. The D: job was active during the probe. For 20,480 events and four public journal writes per event, a straight-line calculation at these observed rates gives about 14,897 seconds on D: and 302 seconds on C: for public journal writes alone. This omits audit, checkpoint and other costs. It is a staging feasibility check with substantial uncertainty. The protocol's 1,800-second learner deadline includes mediator waits.

## Required decision and stop conditions

Provisional proposal for owner review. Use C: for 8 GiB staging and D: for a 96 GiB archive with an independent 96 GiB mirror on another approved device. An alternative host must supply the same isolation and resource guarantees. Do not start before quotas, permissions, actual sustained throughput and two independent restores are verified. Before each job, reconcile the remaining physical jobs and ancillary allocation against free and reserved bytes. Stop if any job exceeds its ceilings, either copy fails verification, the journal diverges, or the remaining capacity cannot cover planned work and failure evidence. Keep all incomplete jobs and original bytes.

A development AppContainer is one possible Windows approach subject to owner choice and separate verification. The current transport alone cannot authorize experimental access. The full pilot requires implementation of the approved sandbox and preflight, complete serial job orchestration, archive and ledger integrations, and independent reproduction. Pilot metrics, comparative results and confirmatory resource projections remain unavailable.

## Restricted development backend

The initial ordinary-process failure remains in the record. The new AppContainer backend creates a fresh test-owned profile with zero capabilities, stages a CPython copy and the learner ZIP in a temporary directory with read/execute permissions, checks the actual token and SID, attaches the job object and resumes the process. The test removes its temporary profile and staging files. The Windows supervisor assigned the learner and evaluator distinct logical CPUs and restored its original affinity.

The first attempt with an unregistered SID failed with WinError 2. A temporary profile with an incomplete environment failed with WinError 203. The wrong startup structure layout caused two probe timeouts and a delayed cleanup. The abandoned temporary interpreter was removed after process exit. Correcting the layout and keeping stderr separate from the public pipe resolved startup. A resource warning exposed a missed stdout close on successful worker termination. The corrected implementation passed the suite with ResourceWarning promoted to an error.

The synthetic private read was denied in the restricted worker. All eleven supervised methods reproduced their public development journals. No external network traffic was used to test token restrictions. The process token contained zero capabilities. The current host still requires owner selection, capacity reservation and archive verification. The actual launcher stops before seed access when the operational manifest is absent.

## Physical placement and recovery probe

The [development probe](host-conformance.json) used temporary directories on C: and D:. Windows reported separate disk extents 0 and 1, eight logical CPUs and 8,966,098,944 available memory bytes. Both copies restored the same 917,504 bytes. A0 and B1 produced the same 32-event public trace in separate workers. These temporary checks establish access at inspection time. The owner must still supply the approved locations, access controls and reservations. The coordinator rechecks the remaining capacity before each group and records the stop with unstarted IDs if the check fails.

## Approved D: profile · E01 v2.1

The [owner decision](../../specs/goal-02/PILOT_STORAGE.md) supersedes the previous capacity proposal. The four directories are on disk 1, with an aggregate 40 GiB reservation. The user, system and local administrator group have access. The [preflight record](d-preflight.json) confirms eight logical CPUs, 9,557,430,272 available memory bytes, 341,254,062,080 free bytes, separate CPU placement, the pinned interpreter and plotting package versions, and synthetic private read denial in all four locations. Both replicas restored 917,504 bytes. The launch repeats the checks before seed access.

The first sustained write test averaged 126.89 ms per fsync over 64 writes. Two such barriers per event would consume 5,197 seconds at that rate. A growing file using synchronous Windows write-through averaged 1.41 ms over 240 records. The final probe wrote 512 records in 0.3984 seconds and reproduced the bytes exactly. Windows write-through keeps each forecast and score durable before feedback. The two copies remain exposed to a single device failure. See [Windows file creation flags](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew).
