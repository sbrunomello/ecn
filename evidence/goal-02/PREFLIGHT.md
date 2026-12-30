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
