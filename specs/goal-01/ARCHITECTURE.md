# Minimal architecture for H01

**Review artifact.** All five diagrams specify proposed behavior. A single host runs a trusted evaluator and an unprivileged learner process with deterministic single-threaded semantics. Bounded messages make the trust boundary independently testable. Process separation permits resource metering and prevents shared object references. A single-process test double is sufficient for unit fixtures.

The first four figures describe the ECN method path. Each comparator runs in its own restricted method process using the same wire contract. B4 maintains only its fixed count bank and selectors. Its checkpoints include all counters, selected model indices and episode cursor. The trusted runner alone holds the global execution ledger and archive destinations.

## Logical architecture

```mermaid
flowchart LR
    World[Private world generator] --> Judge[Evaluator and sequencer]
    Judge -->|Public records| Kernel[Learner integrity kernel]
    Kernel --> Graph[Observed graph and indexes]
    Graph --> Match[Role binding and activation]
    Match --> Predict[ART mixture]
    Predict -->|Forecast| Judge
    Judge --> Archive[Evaluator evidence archive]
    Kernel --> Learn[Learning and admission]
    Learn --> ART[Versioned ART store]
    ART --> Match
    Kernel -->|Audit stream| Archive
```

| Owner | Exclusive mutable state and responsibility |
| --- | --- |
| Generator | Private seeds, hidden guards, event schedule and true graph. Emits only approved projections through evaluator. |
| Evaluator | Public graph mirror, event cursor, mode, budget supervisor, forecast journal, scores, split manifest and feedback barrier. Enforces sequencing independently of the learner. |
| Fixed kernel | Schema checks, sequencing, resource limits, capabilities, checkpoint transactions and one outstanding request. Strategy cannot change these. |
| Graph store | Episode snapshot, current observed revision and lookup indexes. Only validated real observations or resets change this store. |
| Predictor | Reads graph and versioned ART store. Temporary bindings and per-component probabilities are operational memory until feedback. |
| Learning and admission | Sole writer to counts, active/provisional topology and retention records. Episodic ring holds actual discovery evidence. Accounted temporary shadows may be discarded. |
| Recorder | Evaluator-owned append-only experiment artifacts. Receives learner audit records on a bounded output channel. It provides no query path into evidence. |

## Wire contract and event sequence

Use versioned UTF-8 JSON Lines with exact field allowlists. Arrays preserve specified order. IDs are ASCII hex strings. Integers are nonnegative wire values except the internal true-context key. Probability vector elements are finite binary64 numbers serialized with round-trip precision. Reject duplicate/extra keys, malformed lengths, NaN, negative or zero class probabilities, and sums differing from one by more than $10^{-12}$. Do not normalize an invalid forecast. Maximum message sizes are 1 MiB for reset and 64 KiB for any other wire message. Audit logs use their own channel and quota.

| Message | Payload beyond common version and transaction ID | Effect |
| --- | --- | --- |
| Reset | Fresh opaque episode token, vertices sorted by token with type/bit, sorted directed pairs | Replace observed graph at revision 0. Invalidate bindings. Learned weights follow run mode. |
| Stimulus | Step, pre-revision, opcode, actor, target | Request a prediction against the current snapshot. Role order is significant. |
| Forecast | Step, revision, checkpoint version, ordered vector of five probabilities | Evaluator validates and durably journals canonical bytes before feedback. Shadow predictions use a separate training-only evaluation slot. |
| Observed | Step, pre-revision, post-revision, zero or one typed old/new coordinate change | Evaluator releases only after committing forecast and score. Kernel checks old value, derives unique label and advances revision even for an empty edit. |
| Ack | Step, new revision, knowledge version | Permits next stimulus. Trainer either updates or keeps knowledge frozen according to the externally configured phase. |
| End | Last acknowledged revision | Flush trace, record status and close session. |

Transaction identity is the episode token plus step and message kind (reset/end are distinct). Training control declares fit or prospective block at its boundary. Only learner mode and allowed updates are needed. The evaluator retains seed, replicate, hidden rule/branch, split identifier and future stimuli. Every method receives the same authorized mode signals. The wire schema version remains integer 1 under experimental protocol v2. Encode an attribute edit as the tagged tuple [bit, vertex, old, new], an edge edit as [edge, source, target, oldPresence, newPresence], and an empty edit as an empty array. The tags are literal strings and coordinate values are integers 0 or 1. Carry edits as an array of these tuples (length zero or one). Require post-revision = pre-revision + 1 and step = pre-revision. Resolve roles only against the stored stimulus. Reset and end use their own message kind plus episode token, without a numeric step. The evaluator assigns checkpoint/run context out of band and the learner cannot choose its mode.

```mermaid
sequenceDiagram
    participant E as Evaluator
    participant K as Kernel
    participant A as ART predictor
    E->>K: Stimulus at observed revision
    K->>A: Immutable features and model
    A-->>E: Concrete forecast
    E->>E: Validate and persist forecast then score
    E-->>K: Observed edit
    K->>K: Validate diff and commit permitted updates
    K-->>E: Acknowledge revision
```

## ART lifecycle and learning cycle

```mermaid
stateDiagram-v2
    [*] --> Provisional: Observed discrepancy
    Provisional --> Shadow: Discovery nomination
    Provisional --> Discarded: Cap or low gain
    Shadow --> Active: Prospective gate passed
    Shadow --> Discarded: Gate failed
    Active --> Active: Fractional update
    Active --> Retired: Validated replacement
    Retired --> [*]
    Discarded --> [*]
```

```mermaid
flowchart TD
    A[Commit prediction] --> B[Receive confirmed outcome]
    B --> C[Compute error and credit]
    C --> D[Update eligible counts]
    D --> E[Collect bounded observed proposals]
    E --> F[Rank candidates on discovery block]
    F --> G[Score frozen pair on fresh inner block]
    G --> H{All admission checks pass?}
    H -->|Yes| I[Commit new checkpoint]
    H -->|No| J[Keep predecessor]
    I --> A
    J --> A
```

The cycle shows a discovery epoch. Frozen held-out evaluation bypasses learning and admission. Candidate initialization and selection are specified in the [mathematical reference](MATHEMATICAL_REFERENCE.md).

## Learner/evaluator separation

```mermaid
flowchart LR
    subgraph Trusted
        Seeds[Private seed manifest] --> Env[World and answer stream]
        Env --> Gate[Forecast barrier and scorer]
        Gate --> Store[Immutable run evidence]
        Store --> Ledger[Resource ledger and verified archive]
    end
    subgraph Restricted
        L[One isolated method e.g. ECN or B4] --> Mem[Private bounded working set]
    end
    Gate -->|Reset and stimulus| L
    L -->|Forecast only| Gate
    Gate -->|Real edit after score| L
    L -->|Write-only audit| Store
```

Use separate low-privilege process identities or equivalent OS isolation. Mount only the immutable method package and empty private scratch. Disable network, environment inheritance beyond an explicit allowlist, clock-dependent feature input, external commands and access to evaluator source, parent memory, manifests, answer files, other methods and previous runs. Transport cannot enumerate sibling ports or read audit logs. Verify capabilities on the chosen pilot host before unsealing. CI leakage fixtures use synthetic canaries and deny-read checks. Record the executable/configuration digest of each method. Audit submitted code for hand-coded condition-to-edit mappings. Statistical isolation also requires disjoint groups and release control in the [protocol](E01_PROTOCOL.md).

## Consistency, budgets and telemetry

Serialize all decisions in logical time. Store validated observations, tentative knowledge/index writes and cursor in one logical transaction. Journal a forecast before exposing feedback. On crash, restore last complete checkpoint and replay acknowledged records to its cursor. A pending forecast must match journaled bytes or the run fails. Replaying the same observation returns its acknowledgment once already committed. A differing payload with the same ID invalidates the run. Truncated journals retain the valid prefix and the failure record. Stable snapshots include graph, role bindings for pending forecasts, all candidate/active counts, evidence IDs, ring, phase, nomination/gate accumulators, indexes or their rebuild recipe, configuration and version. Keep private evaluator RNG state and outstanding messages in an independent checkpoint.

Use one worker per method. Stable numeric reductions use binary64 in key order, fixed rounding to nearest/ties-to-even, pinned implementation and math library. Specify base-2 loss. Validate exact trace/restart on the same pinned platform. Across ports compare labels and topology exactly and probabilities to $10^{-12}$ absolute deviation on conformance fixtures. Record platform-specific differences and gate flips. Timings, RSS and process identifiers are outside the deterministic digest. A wall-time breach invalidates the run and never selects a partial eligible subset.

Record per event logical cost (features read, bindings examined/fired, index maintenance, propagation rounds, fit and shadow evaluations), graph and topology sizes, probability vector, observed edit, credit and selection lineage. Record separate prediction, observation, matching, index, search, validation, logging and total wall/CPU times, latency quantiles and OS peak resident memory. Counters include empty, invalid and truncated cases. Evidence serialization and evaluator overhead receive separate totals. A counter's zero value is meaningful for unused mechanisms. Checkpoint and evidence byte budgets include serialized and working memory as described in the protocol. The runner measures startup, steady state and total elapsed time separately.

**Testing boundary.** Pure graph/mixture/gate functions have hand-oracle tests. Message timing, permissions, restart and resource failures require process-level tests. An independent scorer rebuilds outcomes from public records. See [implementation acceptance](IMPLEMENTATION_PLAN.md) and [tasks](TASKS.md).
