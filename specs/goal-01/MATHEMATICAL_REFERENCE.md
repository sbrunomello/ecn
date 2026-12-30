# Mathematical reference · E01 profile 1

**Status** The definitions below give measurable semantics to the [canonical model](../../docs/MATHEMATICAL_MODEL.md). The prediction, discovery and selection algorithms are proposals. Algebraic consequences and hand examples are distinguished from hypotheses about performance.

## State, identity and transitions (definitions)

An episode starts from a finite snapshot $G=(V,E,X)$. Each vertex has an opaque token, one immutable type bit and one mutable state bit. $E\subseteq\{(a,b)\in V^2:a\ne b\}$ denotes one directed relation. Both endpoints exist, parallel edges are impossible, and absence in the complete snapshot denotes false. Token equality within an episode defines identity. Tokens have no meaningful magnitude, order or cross-episode correspondence. Learned variables name roles. Resetting installs a new observed snapshot and clears all outstanding bindings.

A stimulus is $(t,o,x,y)$ with a contiguous zero-based episode step, opcode $o$ and two distinct existing entities. The public edit schema has five canonical role-relative labels in this order:

| Label | Effect of applying it to the current $G$ |
| --- | --- |
| 0 | Empty edit, $G'=G$ |
| 1 | Replace the bit at $x$ by its complement |
| 2 | Replace the bit at $y$ by its complement |
| 3 | Toggle membership of $(x,y)$ in $E$ |
| 4 | Toggle membership of $(y,x)$ in $E$ |

These labels supply the space of legal forecast answers to every method. They supply no mapping from context to answer. Resolve toggles on the pre-event graph into explicit old/new attribute values or insert/delete edge operations. Exactly one label accounts for every permitted before/after pair. Indeed each nonempty edit changes one distinct coordinate and both roles are distinct. For an illegal diff, unknown endpoint, self-binding, repeated edit in a transaction, missing observation or out-of-order event, reject the transaction atomically. A repeated acknowledged message can only return its stored acknowledgment. No missing observation becomes label 0.

## ARTs and activation (proposed algorithm)

Write $\tau=(C,U,\Delta,\theta)$. $U$ fixes the opcode and ordered roles, $\phi(X)=x,\phi(Y)=y$. Extract $f=(type_x,type_y,bit_x,bit_y,E_{xy},E_{yx})$ from the immutable pre-event graph. The candidate grammar for $C$ is true or one equality $f_j=b$ with $j=0,\ldots,5$ and $b\in\{0,1\}$. $U$ and $C$ must both hold. $\Delta$ names a nonempty edit $k\in\{1,2,3,4\}$ plus the empty edit and a catch-all. Parameters are nonnegative effective counts. Keys are integer tuples $(o,j,b,k)$, with $j=-1,b=0$ for true. Lexicographic ascending order resolves all ties. One event induces exactly one ordered variable binding per eligible template. The schema permits no extra existential variables or search over unrelated identities.

Each event activates an always-eligible background component with fixed structure plus every matching active ART. Lookup by opcode and the seven satisfied context keys. De-duplicate by ART key and reduce in sorted order. Activation starts at the event endpoints, reads their mutual relation in both directions and stops (zero further propagation rounds). Count graph reads, lookups, misses, examined entries and sorting. A global reference enumerates all active keys and applies identical predicates. No inference changes the observed graph. Incoming simultaneous stimuli are serialized by evaluator step before forecasting or rejected when ordering is ambiguous.

## Outcome model, competition and error (proposed algorithm)

The background has five adaptable counts, initially zero, and predicts $q_0(d)=(1+n_{0d})/(5+\sum n_{0d})$. Its structure stays fixed. For ART $i$, buckets are $0,k_i,*$ with local counts $n_{ib}$ and probabilities $p_{ib}=(1+n_{ib})/(3+\sum_b n_{ib})$. Define $h_i(d)$ as its bucket and multiplicities $m_{i0}=m_{ik_i}=1,\ m_{i*}=3$. Expand to the common concrete alphabet by $q_i(d)=p_{i,h_i(d)}/m_{i,h_i(d)}$. Unknown denotes edits outside this ART's named support. The evaluator scores the realized concrete edit, including those covered only by the catch-all. Malformed edits fall outside the experiment and invalidate the message.

Given active components $A$ including background, give background weight $w_0=1$, unconditional ARTs weight 4, guarded ARTs weight 16. Define

$$
a_i=w_i/\sum_{j\in A}w_j,\quad P_t(d)=\sum_{i\in A}a_i q_i(d),\qquad \ell_t=-\log_2 P_t(d_t).
$$

Overlap describes competing forecasts of an exclusive edit. The mixture cannot add simultaneous incompatible edits. The predictive probability of a next graph is the sum over labels mapping to that graph and zero for unreachable graphs. The outcome alphabet partitions five coordinate changes including the identity. Positivity and normalization follow from smoothing, bucket expansion and convex weights. Scheduling order must preserve this result. Finite positive terms make loss defined without arbitrary evaluator clipping.

After a committed prediction and confirmed observation, update a component's observed bucket by

$$
r_i=\frac{a_i q_i(d_t)}{P_t(d_t)},\qquad n_{i,h_i(d_t)}\gets n_{i,h_i(d_t)}+r_i .
$$

For background $h_0(d)=d$. This is a local online mixture responsibility update. Each training observation contributes one unit in total to production components because $\sum_i r_i=1$. Nonmatching ARTs receive zero. Counts do not decay. Shadow candidate fitting is separately identified in the ledger and never added to production counts a second time. In frozen mode all learnable state, selection state and persistent evidence buffers are read-only. There is still an observed graph and a write-only evaluation trace.

## Worked examples (deductions, synthetic fixtures)

1. Let $bit_x=0,bit_y=1,E_{xy}=1,E_{yx}=0$. Label 3 deletes the forward edge. A second label 3 at the next step inserts it again. A proposed simultaneous deletion plus bit flip has no label. Relabeling both endpoints bijectively preserves the label and the extracted features.
2. Initially background predicts $1/5$ per concrete edit. Consider one matching unconditional ART naming label 3 with zero counts. Its distribution in wire order is $(1/3,1/9,1/9,1/3,1/9)$. For a deletion (label 3), $P(3)=1/25+4/15=23/75$. The background receives $3/23$ and the ART receives $20/23$. For label 4 the probability would instead be $1/25+4/45=29/225$ and the ART would credit its unknown bucket. Both outcomes are scored using the committed forecast. With no match, only background updates.
3. If two ARTs forecast opposite edits on the same edge coordinates, their concrete probabilities compete. A mixture assigns a probability to each valid next graph; a product of independent firings could put mass on an impossible pair. A change in $type_x$ cannot be excused by unknown mass.

## Bounded genesis and selection (proposed algorithm)

One epoch comprises a discovery block and a fresh inner-validation block [specified in the protocol](E01_PROTOCOL.md). Start each discovery block with empty provisional keys and a ring holding this block's 256 real records. Each record retains pre-event features, binding, event, committed probabilities, label, eligibility and evidence ID. In learning order:

1. Forecast with the active model, append confirmed evidence and update active counts. If $d>0$ and its **pre-update** probability was below 0.5, abstract the two endpoints into $X,Y$. Enumerate true first, then the six satisfied feature literals by ascending index, all paired with $o,d$. Create unique inactive keys until 64 provisional slots are filled. Drop later excess keys and log skip counts and reason. An existing key retains its first evidence ID. No sample can create more than seven proposals.
2. At block end checkpoint the production predecessor $M$. Fit each provisional ART's three counts by a single unit per matching row in the discovery ring, including no change and competing outcomes. These are initialization statistics. Require at least four distinct matching events including two different ordered entity pairs. Keep each candidate's replay fit counters separate from cumulative production responsibility, which starts at zero at admission. For capacity 32 active ARTs, a challenger at capacity replaces the active ART with smallest cumulative production responsibility since admission (tie by key). Protect this predecessor for rollback.
3. Form one frozen shadow $M'$ per eligible candidate, with copied predecessor counts, plus the initialized candidate and any proposed retirement. Rank shadows by discovery-block gain $S=\sum_t[\ell(M,t)-\ell(M',t)]-2\Delta c$, where both frozen models rescore the same ring, $c(M)=\sum_i(1+\#\text{literals in }C_i)$ over active ARTs, and $\Delta c=c(M')-c(M)$. This penalizes added structure in **bits-equivalent units**. It is a complexity-regularized surrogate. There is no specified prefix code for models. Evaluate shadows sequentially to bound memory. Nominate the maximal positive $S$ (tie by inserted key), or pass. Discovery rescoring is a selection heuristic, excluded from prospective scores.
4. Score the frozen predecessor and at most one nominated shadow before every outcome on a fresh 256-event inner block. Maintain raw paired losses and per-opcode totals. Promote atomically only if prospective gain per event is at least 0.01 bits **after** subtracting $2\Delta c/256$, candidate matched at least four validation events, every opcode occurs at least once and no opcode suffers mean loss increase above 0.10 bits. Verify all invariants and ceilings. No fitting on inner records. Otherwise discard shadow, retain predecessor and log the reason. Always clear provisional keys and ring at the epoch boundary. Retirement becomes effective only upon promotion. Archive its key, counts, evidence references and checkpoint digest outside learner access.
5. Use the selected checkpoint in the next discovery block. Splitting, merging, composition, variable-depth search and autonomous policy tuning are deferred. The one-literal grammar is the entire abstraction search for E01. At capacity it may miss a useful candidate. Report chronological admission bias and lost proposals.

Budget per epoch is at most $64\times256$ shadow-row rescoring operations plus one shared predecessor pass and the paired inner forecasts. Each shadow model has at most 32 active templates plus background. Key generation can perform up to $7\times256$ attempts. Measure fitting passes separately. Stable checkpoints cover counts, counters, candidate metadata, ring order and graph revision. Failure before promotion restores the last complete transaction.

**Gate example.** For one added guarded ART, $\Delta c=2$. Gross prospective gain of 8 bits across 256 rows yields $(8-4)/256=0.015625$ bits/event. This meets the gain floor. A loss increase of 0.11 bits/event in a protected opcode would still reject the change. These numbers illustrate the decision function.

## Limits of interpretation

Full observability, fixed arity and one edit per stimulus make edit attribution identifiable. Diff uniqueness fails for aliasing roles or multiple simultaneous edits. Unknown input features, latent identity resolution, cascading propagation and continuous outcomes need a different schema and scoring rule. Neither mixture credit nor selection proves causal attribution. Whether the proposed procedure learns useful templates is H01.
