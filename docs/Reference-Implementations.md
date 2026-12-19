# Reference implementations and release readiness

The goal is a tagged reference verifier for every canonical profile. Each
verifier enforces the same applicable Core guarantees and the rules of its
profile. The CLI, source bindings, host adapters, native test integration, and
package distribution fit each ecosystem.

Core 0.2 requires sections 2–12 for a full claim. Its pipeline makes coverage
and mutation testing optional. Resource ceilings apply where the profile
defines them and the spec declares them. MCP is an optional integration.
Unsupported mandatory behavior remains a conformance gap even when a tool
rejects it correctly. A proposed exception to a mandatory rule belongs in the
versioned spec before it can be counted as out of scope.
[Core conformance and pipeline](https://github.com/bradwestness/verifiedmark/blob/v0.2.0/SPEC.md#1-conformance--terminology)

## Release baseline

VerifiedMark `v0.2.4` (`a025b2b819ebeb2fa2d747ce01bcbe3bc9378dea`) freezes all
six canonical ecosystem profiles on the frozen `verifiedmark-core/0.2` and
`verifiedmark-report/0.2` baseline:

- `verifiedmark-wasm/0.2` (frozen at `v0.2.0`)
- `verifiedmark-dotnet/0.2` (frozen at `v0.2.0`)
- `verifiedmark-rust/0.2` (frozen at `v0.2.0`)
- `verifiedmark-python/0.1` (frozen at `v0.2.1`)
- `verifiedmark-go/0.1` (frozen at `v0.2.4`, 10 executable verdicts)
- `verifiedmark-ts/0.1` (frozen at `v0.2.4`, 8 TypeScript and checked JavaScript verdicts)

[VerifiedMark v0.2.4 release](https://github.com/bradwestness/verifiedmark/releases/tag/v0.2.4) ·
[PyPI `verifiedmark==0.2.4`](https://pypi.org/project/verifiedmark/0.2.4/) ·
[Version registry](https://github.com/bradwestness/verifiedmark/blob/main/versions.json)

The tags and distribution links below were verified on 2026-12-18 against
VerifiedMark `v0.2.4` (`a025b2b819ebeb2fa2d747ce01bcbe3bc9378dea`). Each native
verifier carries its own SemVer release and explicitly states any remaining
partial coverage.

| Profile / verifier | Tool tag, commit, and distribution | Available evidence (CI + clean public install) | Remaining partial coverage or next-draft items |
| --- | --- | --- | --- |
| Wasm / Terrane | [`v0.4.0`](https://github.com/bradwestness/terrane/releases/tag/v0.4.0) (`fd9b32e`) · GitHub Releases (`SHA256SUMS.txt` verified) | Installed Linux binary passes default, `--wide`, `--probe-gates` (structured `inputs` + `seed` witnesses, `dependencies` short-circuit), and live `wasm-to-typescript` federation with Portafilter `v0.2.0`. Stage-0 `cli.wasm` implements incoming `## Imports` (`--attestations` + sidecars), `## Implements`, H2 `## State Machine` (`- Verify:`), `## Topology` -> `dependencies`, `digests`, `## Tests` (`bool`/`unit`), inconclusive `## Expect Failure` rejection, and `.wit` aggregates. | Partial: `## Expect Failure` is enforced on `## Tests` specs rather than `## Behavior` specimens (`--probe-core`); bare-metal `terrane-native` fails closed on `## Imports`/`## Implements`; Core §6.3 string predicates and invocation-only fuel metering (`verifiedmark-wasm/0.3`, #57) remain open. |
| .NET / Floorplan | [`v0.6.0`](https://github.com/bradwestness/Floorplan/releases/tag/v0.6.0) (`bbbfdcd`) · [NuGet `Floorplan.Tool 0.6.0`](https://www.nuget.org/packages/Floorplan.Tool/0.6.0) | Clean `dotnet tool install` passes default, `--wide`, all 4 `--probe-gates` (rejects unlisted `public` methods at `export`, emits replay `seed` on wrong examples, stops at failed imports), and all 4 `--probe-core` cases (checked overflow + `## Expect Failure`). CI passes 603/603 tests (`net10.0`/`net11.0`, >90% coverage), `## Tests`, `#### Case`/`@file`, `## Topology`, `## Sequence`, `blake3:`/`sha256:` receipts, and all 6 `.NET 0.3` visibility cases. | Partial: `byte[]` parameters require `- Only: alloc`; `## Invariants` applies to `readonly record struct` value types; cross-profile foreign imports validate receipts and permissions without importing foreign contract axioms or executable ABIs. |
| Rust / Plimsoll | [`v0.5.0`](https://github.com/bradwestness/plimsoll/releases/tag/v0.5.0) (`751ad88`) · [crates.io `cargo-plimsoll 0.5.0`](https://crates.io/crates/cargo-plimsoll/0.5.0) | Clean `cargo install --locked cargo-plimsoll@0.5.0` passes default, `--wide`, all 4 `--probe-gates`, and all 4 `--probe-core` cases. CI passes 343 workspace tests covering `## Tests`, `## Expect Failure` (rejecting inconclusive Z3), `## Topology`, `## Sequence`, `digests` + cross-profile `--attestations`/sidecar receipts, hardened FSM obligations + `ptr_bits`, wrapping/checked/shift ops, `alloc` confinement, and `&mut` frame tests. [Conformance](https://github.com/bradwestness/plimsoll/blob/v0.5.0/CONFORMANCE.md) | Full Core 0.2 + Rust 0.2 coverage across all mandatory stages (`parse`–`simulate`). Optional `coverage` and `mutation` stages remain unimplemented. |
| Python / Antivenin | [`v0.2.0`](https://github.com/bradwestness/antivenin/releases/tag/v0.2.0) (`34357ba`) · [PyPI `antivenin 0.2.0`](https://pypi.org/project/antivenin/0.2.0/) | Clean `uvx --from antivenin==0.2.0` passes default, `--wide`, all 4 `--probe-gates`, and all 4 `--probe-core` cases. CI passes 253 tests (Python 3.10 & 3.14 + Z3 4.13.3 filesystem proof), 44 Core/report structural checks, 15/15 Python verdicts, 24 Antivenin conformance specs, proof-only assume-guarantee foreign `## Imports` + `--attestations`, contract-only `## Interface` abstraction, and participant-aware `## Sequence` dispatch. [Conformance](https://github.com/bradwestness/antivenin/blob/v0.2.0/CONFORMANCE.md) | Partial for executable federation: cross-profile foreign calls are proof-only (no Python FFI/Wasm execution ABI); mutable dataclasses are outside `verifiedmark-python/0.1`; optional `coverage`/`mutation` enforcement gates remain unimplemented. |
| Go / Storeypole | [`v0.2.0`](https://github.com/bradwestness/storeypole/releases/tag/v0.2.0) (`a029143`) · [Go module `v0.2.0`](https://pkg.go.dev/github.com/bradwestness/storeypole@v0.2.0/cmd/storeypole) | Clean `go install ...@v0.2.0` via Go proxy passes **10/10 frozen Go 0.1 verdicts**, default, `--wide`, all 4 `--probe-gates`, and checked overflow (`--probe-core`). Covers `digests`, `--attestations`, overflow-aware record invariants, non-constant typed-nil variables + custom `&E{}` errors + modular cross-package error boundary, cross-package method linking, `[]byte`/enum record fields, and `#### Case` `seed`/`stdout`. [Conformance](https://github.com/bradwestness/storeypole/blob/v0.2.0/CONFORMANCE.md) | Partial: `## Expect Failure` requires a `## Tests` document (`--probe-core`); Go `async`/`net` runtime bindings are deferred to `verifiedmark-go/0.2`; executable cross-profile ABI calls are not yet implemented. |
| TypeScript & JS / Portafilter | [`v0.2.0`](https://github.com/bradwestness/portafilter/releases/tag/v0.2.0) (`d3bca1c`) · [JSR `@bradwestness/portafilter@0.2.0`](https://jsr.io/@bradwestness/portafilter@0.2.0) | Clean JSR CLI run passes **8/8 frozen TS & checked JS verdicts**, default, `--wide`, all 4 `--probe-gates` (including BigInt `#### Simulate` with seed `10`), all 4 `--probe-core` cases in **both TypeScript and checked JavaScript**, and live `wasm-to-typescript` federation with Terrane `v0.4.0`. Covers unified Core §12 gate ordering, checked JS JSDoc parity, effectful/BigInt `## Sequence` & `## Tests`, `digests`, and `blake3:`/`sha256:` receipts. [Conformance](https://github.com/bradwestness/portafilter/blob/v0.2.0/docs/core-conformance.md) | Partial: mutable records, `old(...)` mutation invariants, general collections, mixed-width integer arithmetic, `buf(...)` fuzz generators, and resource `budget` ceilings remain outside `verifiedmark-ts/0.1`. |

## Shared execution evidence

All rows below target frozen `verifiedmark-core/0.2` and `verifiedmark-report/0.2`
using the pinned VerifiedMark `v0.2.4` corpus
(`a025b2b819ebeb2fa2d747ce01bcbe3bc9378dea`). Every emitted JSON report was
validated with `verifiedmark validate-report` (`verifiedmark==0.2.4`).

| Profile ID | Structural & profile vectors | Boundary & `--wide` (`2^53+1`) on installed CLI | `--probe-gates` on installed CLI | `--probe-core` on installed CLI | CI evidence |
| --- | --- | --- | --- | --- | --- |
| `verifiedmark-wasm/0.2` (frozen) | Frozen Core + Wasm fixtures | Pass | Pass (unlisted helper excluded, wrong example `scenario` + `inputs`/`seed`, simulate `seed=10`, missing import `dependencies`) | Checked overflow `proof` (`i64::MAX`); `## Expect Failure` enforced on `## Tests` only | [Terrane CI](https://github.com/bradwestness/terrane/actions/runs/50436871690) · [Release](https://github.com/bradwestness/terrane/actions/runs/50438489184) |
| `verifiedmark-dotnet/0.2` (frozen) | Frozen Core + .NET fixtures | Pass | Pass (unlisted `public` rejected at `export`, wrong example `scenario` + `seed=1`, simulate `seed=10`, missing import `dependencies`) | Pass (checked overflow `proof`, matching/wrong/unexpected-pass `## Expect Failure`) | [Floorplan CI](https://github.com/bradwestness/Floorplan/actions/runs/50428673685) · [Release](https://github.com/bradwestness/Floorplan/actions/runs/50428677549) |
| `verifiedmark-rust/0.2` (frozen) | Frozen Core + Rust fixtures | Pass | Pass (unlisted `pub` rejected at `export`, wrong example `scenario` + `seed=1`/`inputs`, simulate `seed=10`, missing import `dependencies`) | Pass (checked overflow `proof`, matching/wrong/unexpected-pass `## Expect Failure`) | [Plimsoll CI](https://github.com/bradwestness/plimsoll/actions/runs/50427212209) · [Release](https://github.com/bradwestness/plimsoll/actions/runs/50427214988) |
| `verifiedmark-python/0.1` (frozen) | Frozen Core + 15/15 Python verdicts | Pass | Pass (private helper allowed & cross-module blocked, wrong example `scenario` + `inputs`, simulate `seed=10`, missing import `dependencies`) | Pass (checked overflow `proof`, matching/wrong/unexpected-pass `## Expect Failure`) | [Antivenin CI](https://github.com/bradwestness/antivenin/actions/runs/50427371073) · [Release](https://github.com/bradwestness/antivenin/actions/runs/50427395670) |
| `verifiedmark-go/0.1` (frozen) | Frozen Core + 10/10 Go verdicts | Pass | Pass (unlisted export rejected at `export`, wrong example `scenario` + `seed=0`/`inputs`, simulate `seed=10`, missing import `dependencies`) | Checked overflow `proof` (`i64::MAX`); `## Expect Failure` requires `## Tests` | [Storeypole CI](https://github.com/bradwestness/storeypole/actions/runs/50426976256) · [Release](https://github.com/bradwestness/storeypole/actions/runs/50427130914) |
| `verifiedmark-ts/0.1` (frozen) | Frozen Core + 8/8 TS & checked JS verdicts | Pass (TS + JS) | Pass (TS + JS: unlisted export `export`, wrong example `scenario`, BigInt simulate `seed=10`, missing import `dependencies`) | Pass (TS + JS: checked overflow `proof`, matching/wrong/unexpected-pass `## Expect Failure`) | [Portafilter CI](https://github.com/bradwestness/portafilter/actions/runs/50427229625) · [JSR Publish](https://github.com/bradwestness/portafilter/actions/runs/50427682966) |

### Live Wasm-to-TypeScript federation evidence

Running `scripts/check-shared-execution.py wasm-to-typescript` with the
publicly installed **Terrane `v0.4.0`** Linux binary and **Portafilter
`v0.2.0`** from JSR passes end-to-end:

- Terrane `v0.4.0` proves the Wasm producer and compiles the import-free `.wasm`
  module.
- Portafilter `v0.2.0` proves and executes the TypeScript consumer above `2^53`
  using the attested receipt, and rejects a missing receipt, mutated spec bytes,
  and a substituted `.wasm` artifact of the same ABI at `dependencies`.

[Federation fixture](https://github.com/bradwestness/verifiedmark/tree/v0.2.4/conformance/execution/wasm-to-typescript)

## Open Core 0.3 & Profile 0.3 design proposals

Candidate rules for the next specification cycle live under [`proposals/`](https://github.com/bradwestness/verifiedmark/tree/main/proposals)
without mutating the frozen `0.2` specs or schemas:

- [Federation evidence (`proposals/federation-evidence.md`)](https://github.com/bradwestness/verifiedmark/blob/main/proposals/federation-evidence.md) — artifact identity (#42) and effective policy evidence (#50) for `verifiedmark-core/0.3` and `verifiedmark-report/0.3`.
- [Deterministic execution (`proposals/deterministic-execution.md`)](https://github.com/bradwestness/verifiedmark/blob/main/proposals/deterministic-execution.md) — scoped HTTP counts (#67), modeled invocation failures (#68), simulation `let` bindings (#70), sequence participant bindings (#45), one-run fuzz counts (#43, drafted in [PR #77](https://github.com/bradwestness/verifiedmark/pull/77)), Wasm invocation fuel boundary (#57), and Terrane tool-policy separation (#58).
- [.NET 0.3 visibility (`proposals/dotnet-0.3-visibility.md`)](https://github.com/bradwestness/verifiedmark/blob/main/proposals/dotnet-0.3-visibility.md) — already verified in Floorplan `v0.6.0` across all 6 acceptance variants.

## Coordinating tags

1. Choose a frozen Core tag and matching profile revisions, pin the exact
   fixture revision in CI, and fail when required inputs are missing.
2. Run mandatory Core and profile cases, validate emitted CLI reports with the
   reference validator, and exercise both positive and negative cases through
   the tool's public CLI.
3. Cut tags in dependency order (upstream spec/corpus first, then verifiers),
   publish via each repository's normal release workflow, smoke-test the
   installed public artifact in a clean environment, and record exact coverage
   and remaining partial gaps here.

Use the [versioning policy](https://github.com/bradwestness/verifiedmark/blob/main/VERSIONING.md)
for freezes and schema changes.
