# Verification map

| Goal 01 tasks | Requirements | Acceptance | Goal 02 verification target |
| --- | --- | --- | --- |
| T00 | R05 R07 | AC3 AC5 | Host decision, lock and preflight |
| T01 T02 | R01 R03 | AC1 AC3 | Graph, wire and independent diff |
| T03 | R05 R06 | AC6 | Generator, split audit |
| T04 | R03 R05 R07 | AC3 AC5 | Kernel, supervisor, permission probes |
| T05 | R02 R03 R04 | AC2 AC4 | ART reference and credit |
| T06 | R02 R04 | AC4 AC5 | Ring, initialization, ranking and limits |
| T07 | R03 R04 R07 | AC3 AC4 AC7 | Gate, checkpoints and fault injection |
| T08 | R02 R05 R06 | AC2 AC6 | B0–B4, A0–A4 and paired controls |
| T09 | R05 R06 R07 | AC5 AC6 AC7 | Independent scoring, manifest, restore and figures |
| T10 | R05 R06 R07 | AC2 AC5 AC6 AC7 | Pilot, diagnostics and projections |

See [Goal 01 tasks](../goal-01/TASKS.md) for the original dependency graph. A target denotes scope. Completion is recorded separately.

## Executable verification

| Tasks | Development checks | Outstanding gate |
| --- | --- | --- |
| T00 T04 | test_launch, test_supervisor, test_isolation | Owner manifest and reserved host preflight |
| T01 T02 | test_contract, test_sequence, test_process | Full invalid-message matrix |
| T03 | test_storage, test_job, test_sequence | Four private masters and split audit |
| T05 T06 | test_model, test_integration | Pilot observations and lineage |
| T07 | test_runner, test_job, test_supervisor | Full crash boundary matrix |
| T08 | test_controls, test_integration, test_locality, test_program | All pilot controls and diagnostic jobs |
| T09 | test_evidence, test_storage, test_audit, test_figures, test_program | Two verified replicas under the approved shared-disk allocation and complete replay |
| T10 | test_program, test_locality, test_launch | Execute the 92 jobs and generate the pilot report |
