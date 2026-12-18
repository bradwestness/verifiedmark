# Reference implementations and release readiness

The goal is a tagged reference verifier for every canonical profile. Each
verifier should enforce the same applicable Core guarantees and the rules of
its profile. The CLI, source bindings, host adapters, native test integration,
and package distribution should fit the ecosystem.

Core 0.2 requires sections 2–12 for a full claim. Its pipeline makes coverage
and mutation testing optional. Resource ceilings apply where the profile
defines them and the spec declares them. MCP is an optional integration.
Unsupported mandatory behavior remains a conformance gap even when a tool
rejects it correctly. A proposed exception to a mandatory rule belongs in
the versioned spec before it can be counted as out of scope.
[Core conformance and pipeline](https://github.com/bradwestness/verifiedmark/blob/v0.2.0/SPEC.md#1-conformance--terminology)

## Release baseline

VerifiedMark `v0.2.0` supplies the frozen Core and report corpus. `v0.2.1`
includes the frozen Python profile. `v0.2.2` adds shared execution fixtures
for Core `verifiedmark-core/0.2` and report `verifiedmark-report/0.2`. It also
includes snapshots of the Go and TypeScript drafts with their executable
vectors. Those profiles remain drafts. Pin the fixture tag or exact commit
separately from each tool release. [Version registry](https://github.com/bradwestness/verifiedmark/blob/main/versions.json)

The tags and distribution links below are a snapshot as of 2026-12-18. The
evidence column describes the verifier's checks and documented coverage. Each
full-conformance claim needs evidence for the installed tool version against
the relevant Core and profile revisions.

| Profile / verifier | Tool tag and distribution | Available evidence | Work toward a fully conformant reference release |
| --- | --- | --- | --- |
| Wasm / Terrane | [`v0.2.0` GitHub release](https://github.com/bradwestness/terrane/releases/tag/v0.2.0) | The test suite exercises Core and Wasm parser fixtures, JSON reports, selected Z3 and execution cases, and both native and self-hosted paths. [Conformance tests](https://github.com/bradwestness/terrane/blob/main/crates/terrane/tests/verifiedmark_conformance.rs) | Account for each mandatory gate on the designated reference CLI. Verify invocation fuel across host page sizes for the next Wasm draft and smoke-test solver discovery for the native CLI in supported installations. |
| .NET / Floorplan | [`v0.5.1` GitHub release](https://github.com/bradwestness/Floorplan/releases/tag/v0.5.1) · [NuGet](https://www.nuget.org/packages/Floorplan.Tool/0.5.1) | The installed tool passed the shared boundary proofs and examples. CI matches vendored Core and .NET fixtures and validates emitted reports. [Coverage](https://github.com/bradwestness/Floorplan/blob/v0.5.1/docs/Spec-Format.md#verifiedmark-conformance-status) | Verify the .NET native bindings and fault behavior end to end. The missing-import probe found that this release proceeds to proof and concrete examples after the failed dependency. |
| Rust / Plimsoll | [`v0.3.0` GitHub release](https://github.com/bradwestness/plimsoll/releases/tag/v0.3.0) · [crates.io](https://crates.io/crates/cargo-plimsoll/0.3.0) | The installed Cargo subcommand passed the shared boundary proofs and examples and rejected a wrong table row. CI covers the pinned structural corpus, reports, and Rust native tests. [Conformance tests](https://github.com/bradwestness/plimsoll/blob/v0.3.0/crates/plimsoll-core/tests/verifiedmark_conformance.rs) | Exercise file-backed cases, foreign receipts, portable pointer widths, mutable borrows, and panic-freedom through the Cargo entry point. [Plimsoll roadmap](https://github.com/bradwestness/plimsoll/blob/v0.3.0/ROADMAP.md) |
| Python / Antivenin | [`v0.1.2` GitHub release](https://github.com/bradwestness/antivenin/releases/tag/v0.1.2) · [PyPI](https://pypi.org/project/antivenin/0.1.2/) | The release audit passed 44 Core/report checks, 15 Python runtime vectors, and 24 Antivenin conformance specs. The public wheel passed the shared proof and examples. [Audit](https://github.com/bradwestness/antivenin/blob/v0.1.2/CONFORMANCE.md) | The filesystem key fixture in Antivenin #25 still times out on Z3 4.13.3. It passes on Z3 5.5.0. Extend the shared runtime evidence. [Antivenin #25](https://github.com/bradwestness/antivenin/issues/25) |
| Go / Storeypole | [`v0.1.1` GitHub release](https://github.com/bradwestness/storeypole/releases/tag/v0.1.1) · [Go module](https://pkg.go.dev/github.com/bradwestness/storeypole@v0.1.1/cmd/storeypole) | Partial Core execution coverage. CI checks six shared Go draft verdicts and the common proof and example boundary. [Coverage and gaps](https://github.com/bradwestness/storeypole/blob/v0.1.1/CONFORMANCE.md) | Close the declared type and capability gaps, exercise the supported interop boundary, and agree on the profile's native Go subset before freezing it. Preserve normal Go packages and generated native tests. |
| TypeScript and JavaScript / Portafilter | [`v0.1.1` GitHub release](https://github.com/bradwestness/portafilter/releases/tag/v0.1.1) · [JSR](https://jsr.io/@bradwestness/portafilter@0.1.1) | Partial Core execution coverage. CI checks four JS/TS draft verdicts and the common signed 64-bit proof and example boundary in both languages. [Coverage by Core section](https://github.com/bradwestness/portafilter/blob/v0.1.1/docs/core-conformance.md) | Complete required gate ordering, mutable state and collection proofs, portable integer simulations, and effectful sequences and native suites. Freeze the draft after both languages cover the specified behavior. Keep React, Vue, and bundler adapters independent of mandatory Core gates. |

## Shared execution evidence

The shared `inclusive-limit` pair proves a signed 64-bit predicate and runs
three examples bracketing the boundary. The runner then changes `<=` to `<`
in the native implementation. It requires a `proof` failure with the exact
counterexample `value = 7` and validates both reports. The `--wide` variant checks the same
guarantees at `9007199254740993`, including exact report serialization. The
runner calls each tool's normal CLI. See the [corpus instructions](https://github.com/bradwestness/verifiedmark/blob/main/conformance/README.md#shared-execution).

All rows below use Core `verifiedmark-core/0.2` and report
`verifiedmark-report/0.2`. The CI links identify the source runs checked in the
audit. The installed column records independent runs against the tagged
artifacts in the release table. Parser and schema checks cover the published
corpora. The shared execution check covers one proof and example boundary.
Core and report schema 0.2 were frozen at VerifiedMark
`v0.2.0` (`3dcc2150369b735473c713cfd31edaed0d92d289`). The Python profile
was frozen at `v0.2.1` (`ef0fb66ac2f5dcb33b581234308dc67863c8e2b4`).
The coordinated CI checks use the shared fixture revision
`v0.2.2` (`440f4bcf4ec22079a4be5d0c66dba755922cddc6`), including the
Python, Go, and JS/TS verdict vectors.

| Profile ID | Structural checks on source | Report checks | Shared case on the installed CLI | CI evidence |
| --- | --- | --- | --- | --- |
| `verifiedmark-wasm/0.2` | Frozen Core and Wasm fixtures | Frozen report corpus and the emitted reports | Pass | [Terrane](https://github.com/bradwestness/terrane/actions/runs/50383653686) |
| `verifiedmark-dotnet/0.2` | Frozen Core and .NET fixtures | Frozen reference and the emitted reports | Pass | [Floorplan](https://github.com/bradwestness/Floorplan/actions/runs/50388063116) |
| `verifiedmark-rust/0.2` | Frozen Core and Rust fixtures | Frozen report fixtures and the emitted reports | Pass | [Plimsoll](https://github.com/bradwestness/plimsoll/actions/runs/50388802284) |
| `verifiedmark-python/0.1` | Frozen Core and Python profile vectors | Frozen report fixtures and the emitted reports | Pass | [Antivenin](https://github.com/bradwestness/antivenin/actions/runs/50386889976) |
| `verifiedmark-go/0.1` draft | Frozen Core and pinned Go draft vectors | Frozen reference and the emitted reports | Pass | [Storeypole](https://github.com/bradwestness/storeypole/actions/runs/50386907850) |
| `verifiedmark-ts/0.1` draft | Frozen Core and pinned JS/TS draft vectors | Frozen reference and the emitted reports | TypeScript and checked JavaScript pass. | [Portafilter](https://github.com/bradwestness/portafilter/actions/runs/50387441803) |

### Mandatory coverage still to establish across all six verifiers

| Core area | Shared evidence or reproducible case to establish |
| --- | --- |
| §§2–3, 12 | Run the frozen structural corpus, then present one valid paired module with an undeclared export and a separate module with both a missing dependency and a false contract. Check that the export is rejected and dependency resolution stops the latter at `dependencies`. |
| §4 | Pair a pure spec with an implementation that calls a filesystem port. Separately give a child manifest a capability that its parent removes. Require rejection at the prescribed gate in each independent case. |
| §§5–7 | Use `inclusive-limit` for signed comparisons and counterexamples. Add checked overflow at the signed boundary, a mutable record whose invariant breaks after a call, and an execution that exceeds a declared profile ceiling. |
| §8 | Use the three `inclusive-limit` examples and `--probe-fuzz`. Exercise a replay divergence, an unexpected virtual HTTP method or body, and a mismatch on a concrete file-backed example. Check stage and replay inputs. |
| §9 | Set up two sequence participants with the same export name, omit a reachable state transition, and claim a topology that leaves out an actual import. Each specimen should isolate the rule it exercises. |
| §10 | Refute an implementation of an interface, substitute a dependency with the same spec text, and test stale policy on a foreign import. Use the draft federation rules for draft receipts and boundary mappings. |
| §11 | Run one native suite with passing and failing checks. For a spec declaring `Expect Failure`, compare the matching gate, a different failed gate, and an unexpected success. |

Coverage, mutation testing, MCP, and ecosystem integrations remain optional.
Budget checks require an applicable profile ceiling. Native bindings, type
mappings, and host ports need profile-specific pairs as well. The verifier
notes in the release table track these separately.

### Concrete gate probes

Run `scripts/check-shared-execution.py --probe-gates PROFILE COMMAND verify --json`
to compare execution failures while keeping the underlying implementation
fixed. A wrong table row expects `false` for input `7`. The simulation
checks the same false assertion with replay seed `10`. A third case supplies
a missing foreign import and the off-by-one source together to check that the
dependency gate runs before proof.

| Case | Observed release behavior | Gap to close |
| --- | --- | --- |
| Wrong example | Terrane, Floorplan, Antivenin, Storeypole, and Portafilter reported `scenario`. Plimsoll 0.2.0 reported `ok` and counted three parsed rows. Plimsoll 0.3.0 now fails at `scenario` with the input and seed. | The replay witness and concrete inputs must come from actual execution. Terrane 0.2.0 omitted the wrong row's witness. |
| False integer simulation | Terrane, Floorplan, Plimsoll, Antivenin, and Storeypole reported `simulate` with seed `10`. Portafilter rejected the portable BigInt contract's simulation block at `parse`. | Run checked JavaScript and TypeScript simulations with portable integers. The pure Number/boolean path already implements simulation. |
| Failed import before proof | All six reported `dependencies` on the missing import. Floorplan 0.5.1 also reported the later proof and scenario failures. | Terrane reports that `## Imports` verification is unsupported when it is the consumer. The Wasm-to-TypeScript probe exercises a positive executable import and separates receipt and artifact failures. |

### Executable Wasm to TypeScript import

The shared federation case uses Terrane's CLI to prove the Wasm producer
and compile its source. A test orchestrator supplies digests for the checked
spec and emitted artifact. Portafilter proves the TypeScript consumer and
executes its call with a signed integer above `2^53`. It rejects a missing
receipt, changed spec bytes, and an artifact substitute at `dependencies`.
This exercises one import-free ABI and the current Portafilter report
extension. Effective-policy evidence and native mappings for the remaining
profile pairs are still open. [Federation fixture](https://github.com/bradwestness/verifiedmark/tree/main/conformance/execution/wasm-to-typescript)

### One-run fuzz endpoint behavior

The initial audit on Terrane 0.2.0, Floorplan 0.5.0, Plimsoll 0.2.0,
Antivenin 0.1.1, Storeypole 0.1.0, and Portafilter 0.1.0 found that all
six accept a singleton generator. The
`--probe-fuzz` mode then tests the range `6..=8` with properties that fail
only at `6` or only at `8`. Terrane, Floorplan, and Plimsoll detect the lower
endpoint and miss the upper one. Terrane reports the detected failure at
`tool` with an SMT witness. Floorplan and Plimsoll use `scenario` with a fuzz
seed and input. Antivenin and Storeypole detect both endpoints and report
each failure at `scenario`. Portafilter rejects the varying range at `parse`.
The Core 0.3 draft counts required endpoint calls within the declared total
and rejects this varying one-run range. [Core 0.3 fuzz draft](https://github.com/bradwestness/verifiedmark/pull/77) [VerifiedMark #43](https://github.com/bradwestness/verifiedmark/issues/43) · [Draft PR #72](https://github.com/bradwestness/verifiedmark/pull/72)

## Coordinating tags

1. Choose a Core tag and the corresponding profile revision for the release
   candidate. Record the exact fixture revision in CI and make missing input
   fail the configured corpus check.
2. Run the mandatory Core and profile cases, validate CLI reports with the
   reference validator, and reproduce at least one meaningful regression on
   the candidate. Keep optional and tool-specific features in the tool's own
   integration tests.
3. Prepare tags in dependency order. Publish a frozen profile after its
   candidate implementation and shared vectors demonstrate the specified
   behavior. Run the verifier release against that tag, then smoke-test the
   installed artifact in its native distribution channel. Update the tool's
   conformance notes and the project listing with the same verified claims.

Use the existing [versioning policy](https://github.com/bradwestness/verifiedmark/blob/main/VERSIONING.md)
for freezes and schema changes. Independent patch releases may ship fixes
with an accurate partial-coverage statement while the full-conformance work
continues.
