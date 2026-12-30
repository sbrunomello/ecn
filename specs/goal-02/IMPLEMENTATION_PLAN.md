# Execution plan

Use a test-first sequence with the [Goal 01 milestones](../goal-01/IMPLEMENTATION_PLAN.md). Each increment runs its own fixtures and all preceding tests. Record the exit status before advancing. Test seeds and hand-built events are dedicated to conformance. Keep the pilot and confirmatory cohorts separate.

1. M1 validates the public graph, wire, independent diff and statistical oracles. Enumerate 320 valid coordinate cases, both token assignments, illegal transactions and exact gate boundaries.
2. M2 validates the private generator against the published vector, then sequences a synthetic persistence episode through a process pipe. Test the journal, duplicates, recovery and resource failures. Require a separate OS permission test before real data.
3. M3 tests empty startup, matching, mixture, credit and indexed/scan parity at 1e-12 and exact replay.
4. M4 tests the 256-row ring, proposal caps, fit rescoring, prospective gate, rollback and retirement.
5. M5 tests the fixed comparators, ablations, phase forks, independent analysis, archive restoration and ledger. Verify A0/B1 and A2/ECN equality before aliasing.
6. M6 requires verified host and archive allocations before pilot seed generation. Run serial paired jobs and diagnostics, preserve complete evidence, regenerate figures, compute central and stress projections and submit a draft review. Stop at the confirmation gate.
