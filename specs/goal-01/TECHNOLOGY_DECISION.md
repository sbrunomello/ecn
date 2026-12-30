# ADR 001 · Implementation language for the first E01 reference

**Accepted for the initial reference implementation.** On 2026-12-30 the project owner approved CPython 3.14 in the Goal 01 scientific review. Pin the exact patch build before the pilot. Start with standard-library records, integer-indexed storage, five scalar probabilities and process pipes. The learner and evaluator can share a wire specification. Their installations and authorities are separate. Dependency and host choices remain open.

## Workload and evidence

E01 binds two known endpoints per stimulus and maintains a small mutable relation plus bounded template tables. Exact ordering, inspection of proposals and independent scoring matter more to this stage than dense matrix throughput. Runtime and memory rankings below are workload judgments. No ECN benchmark has been performed.

| Criterion | Python | Rust | Java 21 | C++ |
| --- | --- | --- | --- | --- |
| Graph mutation | Tuple keys or flat byte rows. NetworkX DiGraph supports directed topology and attributes. | Index arenas or petgraph with typed weights and selectable index stability. | Primitive arrays or JGraphT directed attributed objects with explicit edge/vertex identity. | Packed arrays or typed adjacency containers. Iterator and ownership lifetimes need review across edits. |
| Numerics | Scalar float and math library suffice. Batched arrays could amortize interpreter dispatch later. | Scalar f64 with explicit layout. | Primitive double arrays with predictable evaluation order in a serial loop. | Scalar double, optional Eigen for larger kernels. Compiler floating-point options affect replay. |
| Memory control | Boxed objects and dictionaries add overhead. Compact byte storage can bound graph payload. | Ownership and contiguous buffers afford explicit lifetimes and layout. | Primitive arrays reduce boxing. Heap, GC and process RSS need separate observation. | RAII and allocation strategy give layout control. Invalidated references can corrupt state. |
| Runtime expectations | Per-binding Python loops may dominate. Measure end-to-end before optimization. | Compiled bounded loops suit dense scans and allocation-sensitive matching. | Warm JVM and JIT can favor long streams. Account for cold starts and GC pauses. | Native kernels allow specialized hot loops. Include build flags and allocation costs. |
| Profiling | cProfile for attribution and OS process counters for peak RSS. | Native sampling profiler and explicit allocation counters. | Flight Recorder and process metrics distinguish allocation, compilation and pauses. | Native sampling, counters and sanitizer builds. Measure performance in a separate optimized build. |
| Determinism | Sort keys, pin interpreter and math platform. | Sort hash-map output, pin toolchain/target. | Fix iteration, runtime and serialization. | Fix compiler, FP flags and library versions. Avoid unchecked behavior. |
| Experiment iteration | Direct schema/fixture inspection, small runner and standard test suite. | More setup for typed model changes, compiler catches stale consumers. | Records and static types suit stable contracts. JVM setup adds runner packaging work. | Explicit types and rebuilds raise initial fixture and instrumentation cost. |
| Tests | unittest and byte-level replay fixtures. | cargo test includes unit, integration and documentation tests. | JUnit or a fixture harness, process-level replay. | CTest with fixture executable and sanitizer builds. |
| Maintenance | Clear small reference, risk of dynamic schema drift mitigated by wire validation. | Enforced ownership improves refactoring safety at the cost of contributor learning time. | Managed memory and conventional tooling support long-lived services and teams. | Greater review burden for ownership, compiler differences and build matrix. |
| Hardware portability | Interpreter needed per target. Native extension wheels become a constraint if introduced. | Compile for supported target triples and verify each artifact. | Reuse bytecode where a compatible JVM exists. | Build and verify a native binary for each OS, ABI and architecture. |

Examples establish available capabilities. They do not supply comparative timings. [NetworkX DiGraph](https://networkx.org/documentation/stable/reference/classes/digraph.html), [CPython 3.14 profilers](https://docs.python.org/3.14/library/profile.html), [petgraph](https://docs.rs/petgraph/latest/petgraph/), [Rust ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html), [Cargo tests](https://doc.rust-lang.org/cargo/commands/cargo-test.html), [JGraphT](https://jgrapht.org/), [Java 21 Flight Recorder](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jfr.html), [Eigen](https://libeigen.gitlab.io/), [Clang AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html).

## Decision matrix

Ordinal design estimates range from 1 (high engineering cost for E01) to 3 (good fit). The weights prioritize a reviewable scientific reference. Weighted total is the sum of weight times rating, maximum 30.

| Criterion | Weight | Python | Rust | Java | C++ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speed of changing and independently inspecting small experiments | 4 | 3 | 2 | 2 | 1 |
| Replay, testing and maintainable contracts | 3 | 3 | 3 | 3 | 2 |
| Layout and throughput headroom | 2 | 1 | 3 | 2 | 3 |
| Single-host setup and portable replication | 1 | 3 | 2 | 3 | 2 |
| Weighted total | | 26 | 25 | 24 | 18 |

The one-point lead over Rust depends on the priority of iteration. Moving one weight unit from iteration to layout gives Rust 26 and Python 24. If the pilot misses the declared ceilings, retain the reference fixtures, profile graph reads, selection and logging, and present a new owner decision before changing technology. Java is credible for a team already operating JVM infrastructure. C++ is attractive if later measurements justify low-level specialization.

## Representation and approval

Binary-valued observed features and categorical uncertainty already have explicit types. “Unknown” is predictive probability over concrete edits. A ternary arithmetic or storage format solves no demonstrated E01 constraint, so no encoding experiment is proposed. Physical packing can later be measured with identical wire records and predictions.

**Scope of approval.** Production technology remains open. Any optimization or migration proposal must identify a measured bottleneck, attach reproducible profiles and experimental results, and compare cost, quality and replay on equivalent workloads. Record the exact build, host and environment in the Stage 02 goal. Persistence backend, service framework, accelerator and license remain independent decisions. The pilot must record time per event, peak RSS, bytes per ART and replay agreement on the selected host.
