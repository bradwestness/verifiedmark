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
includes the frozen Python profile. Go and TypeScript are canonical working
drafts with executable vectors on `main`. Pin draft vectors by commit until
their profiles have release tags. Tool releases and profile versions are
independent. [Version registry](https://github.com/bradwestness/verifiedmark/blob/main/versions.json)

The tags below are a snapshot as of 2026-12-18. The evidence column describes
the verifier's checks and documented coverage. A tag establishes a version to
install and test. Each full-conformance claim needs evidence for that tool
version against the relevant Core and profile revisions.

| Profile / verifier | Tool tag | Available evidence | Work toward a fully conformant reference release |
| --- | --- | --- | --- |
| Wasm / Terrane | [`v0.2.0`](https://github.com/bradwestness/terrane/tree/v0.2.0) | Core and Wasm parser fixtures, JSON report checks, selected Z3 and execution cases. Terrane also tests its native and self-hosted paths. [Conformance tests](https://github.com/bradwestness/terrane/blob/main/crates/terrane/tests/verifiedmark_conformance.rs) | Account for each mandatory gate on the designated reference CLI. Verify invocation fuel across host page sizes for the next Wasm draft. |
| .NET / Floorplan | [`v0.5.0`](https://github.com/bradwestness/Floorplan/tree/v0.5.0) | The vendored Core and .NET Markdown fixtures match `v0.2.0`. Roslyn, CLI report tests, and executable samples are in CI. Floorplan documents Core and .NET conformance. [Fixtures](https://github.com/bradwestness/Floorplan/tree/main/tests/Floorplan.Tests/Conformance) · [Coverage claim](https://github.com/bradwestness/Floorplan/blob/main/docs/Spec-Format.md#verifiedmark-conformance-status) | Add the frozen report classification fixtures and validate emitted CLI reports. Identify runnable evidence for each mandatory gate, including the native bindings and fault behavior promised by the .NET profile. |
| Rust / Plimsoll | [`v0.2.0`](https://github.com/bradwestness/plimsoll/tree/v0.2.0) | Core and Rust parser fixtures, report checks, Rust analyzer and proof tests, native tests and executable examples. [Conformance tests](https://github.com/bradwestness/plimsoll/blob/main/crates/plimsoll-core/tests/verifiedmark_conformance.rs) | Verify cross-profile receipt consumption end to end. Exercise the Rust-specific guarantees through the Cargo entry point, including portable pointer widths, mutable borrows, and panic-freedom. [Plimsoll roadmap](https://github.com/bradwestness/plimsoll/blob/main/ROADMAP.md) |
| Python / Antivenin | [`v0.1.1`](https://github.com/bradwestness/antivenin/tree/v0.1.1) | Antivenin reports complete Core coverage and runs a release-pinned audit on Python 3.10 and 3.14. The short-circuit guard fix and its shared fixture landed after this tag. [Audit](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md) | Include the new Python vector in the next release audit and smoke-test the installed wheel. Use Antivenin's positive and negative audit cases as a starting point for shared Core execution evidence. |
| Go / Storeypole | [`v0.1.0`](https://github.com/bradwestness/storeypole/tree/v0.1.0) | Partial Core execution coverage. The draft has six shared verdict vectors covering source binding, checked arithmetic and byte length, trailing errors, and mutation. [Coverage and gaps](https://github.com/bradwestness/storeypole/blob/main/CONFORMANCE.md) | Close the declared type and capability gaps, exercise the supported interop boundary, and agree on the profile's native Go subset before freezing it. Preserve normal Go packages and generated native tests. |
| TypeScript and JavaScript / Portafilter | [`v0.1.0`](https://github.com/bradwestness/portafilter/tree/v0.1.0) | Partial Core execution coverage. The draft has four shared verdict vectors covering BigInt, optional records, and checked JavaScript. [Coverage by Core section](https://github.com/bradwestness/portafilter/blob/main/docs/core-conformance.md) | Complete required gate ordering, mutable state and collection proofs, and effectful sequences and native suites. Freeze the draft after TypeScript and checked JavaScript coverage matches its stated contract. Keep React, Vue, and bundler adapters independent of the mandatory Core gates. |

## Shared execution evidence

Use the upstream Core Markdown and report fixtures for structural checks.
For each mandatory Core area, add paired native implementations with shared
expectations for success, failure stage, and any required witness. Include a
case whose structure is valid and whose implementation violates the contract.
The same spec grammar and outcome can be exercised by a Go package, a Cargo
crate, a .NET project, a Python package, a Wasm component, or an ES module.
Native adapters should use the tool's normal verification entry point.

Start with rows for source pairing and export checks, manifest attenuation,
contracts and invariants, effect confinement, scenarios and replay, diagrams,
composition and federation, and expected failures. Keep the scenario and
federation cases aligned with the current Core version they test. Rules under
discussion can have separate draft fixtures until the next Core revision is
adopted. Use the existing expected-verdict manifests for profile-specific
cases so downstream repositories can test them without copying the pairs.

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
