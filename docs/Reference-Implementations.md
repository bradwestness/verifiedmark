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
[Core conformance and pipeline](https://github.com/bradwestness/verifiedmark/blob/v0.2.4/SPEC.md#1-conformance--terminology)

## Release baseline & active 0.3 working draft

- **Frozen `0.2` baseline (`v0.2.4`, `a025b2b819ebeb2fa2d747ce01bcbe3bc9378dea`):** Freezes all six canonical ecosystem profiles (`verifiedmark-wasm/0.2`, `verifiedmark-dotnet/0.2`, `verifiedmark-rust/0.2`, `verifiedmark-python/0.1`, `verifiedmark-go/0.1`, `verifiedmark-ts/0.1`) on `verifiedmark-core/0.2` and `verifiedmark-report/0.2`. [VerifiedMark v0.2.4 release](https://github.com/bradwestness/verifiedmark/releases/tag/v0.2.4) · [PyPI `verifiedmark==0.2.4`](https://pypi.org/project/verifiedmark/0.2.4/)
- **Active `0.3` working draft (`main`, PR #86 / #88 / #89, `2faeae7`):** Opens the holistic `0.3` draft across `verifiedmark-core/0.3`, append-only `v0.3` JSON Schemas (`verify-report.v0.3`, `ast.v0.3`, `oracle-mcp.v0.3`), and all six canonical ecosystem profiles (`verifiedmark-wasm/0.3`, `verifiedmark-dotnet/0.3`, `verifiedmark-rust/0.3`, `verifiedmark-python/0.2`, `verifiedmark-go/0.2`, `verifiedmark-ts/0.2`) — dogfooded across all six verifiers on `main` (see [Core 0.3 dogfooding readiness](#core-03--report-03-dogfooding-readiness)). [Version registry](https://github.com/bradwestness/verifiedmark/blob/main/versions.json)

The tags and distribution links below were verified on 2026-12-18 against the
frozen VerifiedMark `v0.2.4` (`a025b2b819ebeb2fa2d747ce01bcbe3bc9378dea`) corpus.
All six verifiers now pass **4/4 `--probe-core`** checks, default + `--wide`
(`2^53+1`) shared execution, `--probe-gates`, and safe in-job docs/site CI path
filtering while preserving required branch-protection checks.

| Profile / verifier | Tool tag, commit, and distribution | Available evidence (CI + clean public install) | Remaining notes / next-draft items |
| --- | --- | --- | --- |
| Wasm / Terrane | [`v0.5.0`](https://github.com/bradwestness/terrane/releases/tag/v0.5.0) (`6906be6`) · GitHub Releases (9 assets + `SHA256SUMS.txt`) | Clean-installed Linux binary passes default, `--wide`, `--probe-gates`, **4/4 `--probe-core`** (`## Expect Failure` on `## Behavior` specs), and **live `wasm-to-typescript` federation** with Portafilter `v0.3.0`. Adds invocation-only Wasm fuel isolation (`#57`), all 8 Core §6.3 portable string predicates in SMT + Fuzz, `terrane-native` `## Imports` + fail-closed `## Implements`, and bit-exact self-hosting (`Stage 2 == Stage 3`, zero-Rust `terrane-native` `s1 == s2`). CI path filtering: PR #218. | Bare-metal zero-Wasmtime `terrane-native` intentionally fails closed at `dependencies` for `## Implements` behavioral subtyping (fully supported in `terrane` / `cli.wasm`). Downstream `verifiedmark-report/0.3` `evidence[]` adoption planned for `0.3` freeze. |
| .NET / Floorplan | [`v0.7.0`](https://github.com/bradwestness/Floorplan/releases/tag/v0.7.0) (`4bf771a`) · [NuGet `Floorplan.Tool 0.7.0`](https://www.nuget.org/packages/Floorplan.Tool/0.7.0) (4 packages) | Clean `dotnet tool install Floorplan.Tool --version 0.7.0` (`dotnet-fp --version` → `floorplan 0.7.0`) passes default, `--wide`, 4/4 `--probe-gates`, and **4/4 `--probe-core`**. Adds cross-profile foreign `## Imports` contract axiom propagation + `--attestations <file>`, mutable `record struct`/`record class`/`class` `## Invariants`, and read-only `byte[]`/`ReadOnlySpan<byte>`/`ReadOnlyMemory<byte>` (incl. `@file(...)`) in `- Only: pure` specs (`FP0003` guards mutation/allocation). CI passes 608/608 `Floorplan.Tests` (`net10.0` + `net11.0`, >90% line coverage). CI path filtering: PR #50. | Executable cross-profile foreign ABIs (e.g., Wasm/FFI execution) remain outside `.NET 0.2`; proof-only assume-guarantee axioms are fully verified. |
| Rust / Plimsoll | [`v0.6.0`](https://github.com/bradwestness/plimsoll/releases/tag/v0.6.0) (`77d7804`) · [crates.io `cargo-plimsoll 0.6.0`](https://crates.io/crates/cargo-plimsoll/0.6.0) (4 crates) | Clean `cargo install --locked cargo-plimsoll --version 0.6.0` passes default, `--wide`, 4/4 `--probe-gates`, **4/4 `--probe-core`**, and opt-in `--coverage --min-coverage 100 --mutation --min-mutation 100 --json` (`summary.branch_coverage`, `summary.mutation_completeness`, honoring `SPEC.md` §12 mutant kill ordering outside `Given`, validated via `verifiedmark validate-report`). [Conformance](https://github.com/bradwestness/plimsoll/blob/v0.6.0/CONFORMANCE.md) · CI path filtering: PR #34. | **Full Core 0.2 + Rust 0.2 coverage across all mandatory and optional stages (`parse`–`mutation`).** |
| Python / Antivenin | [`v0.3.0`](https://github.com/bradwestness/antivenin/releases/tag/v0.3.0) (`d6ff1de`) · [PyPI `antivenin 0.3.0`](https://pypi.org/project/antivenin/0.3.0/) | Clean `uv pip install antivenin==0.3.0` / `uvx` passes default, `--wide`, 4/4 `--probe-gates`, **4/4 `--probe-core`**, 15/15 Python verdicts, and `--min-coverage 100 --min-mutation 100 --json`. Adds zero-dependency pure-Python WebAssembly 1.0 MVP executor for executable `.wasm` foreign imports via `extensions.artifact_digests` (`sha256:`/`blake3:`) and optional `coverage`/`mutation` enforcement gates. CI passes 264 pytest tests across Python 3.10 & 3.14. [Conformance](https://github.com/bradwestness/antivenin/blob/v0.3.0/CONFORMANCE.md) · CI path filtering: PR #34. | **Full Core 0.2 + Python 0.1 coverage across all mandatory and optional stages, including executable `.wasm` federation.** Mutable dataclasses remain intentionally outside `verifiedmark-python/0.1`. |
| Go / Storeypole | [`v0.3.0`](https://github.com/bradwestness/storeypole/releases/tag/v0.3.0) (`1f9e9a5`) · [Go module `v0.3.0`](https://pkg.go.dev/github.com/bradwestness/storeypole/cmd/storeypole@v0.3.0) | Clean `go install ...@v0.3.0` via `proxy.golang.org` passes **10/10 frozen Go 0.1 verdicts**, default, `--wide`, 4/4 `--probe-gates`, and **4/4 `--probe-core`** (`## Expect Failure` on `## Behavior`). Adds zero-dependency pure-Go WebAssembly 1.0 executor (`internal/wasmexec` + `//storeypole:wasm` + `extensions.artifact_digests`) and modeled deterministic `net` (`net.Dial`/`net.Conn`) & `async` (`context`/`sync.WaitGroup`) virtual-host capability bindings. [Conformance](https://github.com/bradwestness/storeypole/blob/v0.3.0/CONFORMANCE.md) · CI path filtering: PR #16. | **Full Core 0.2 + Go 0.1 coverage across all 9 Core capabilities (`pure` through `net` & `async`) and executable `.wasm` federation.** Optional `coverage`/`mutation` stages not yet implemented. |
| TypeScript & JS / Portafilter | [`v0.3.0`](https://github.com/bradwestness/portafilter/releases/tag/v0.3.0) (`b43ab17`) · [JSR `@bradwestness/portafilter@0.3.0`](https://jsr.io/@bradwestness/portafilter@0.3.0) | Clean JSR install passes **8/8 frozen TS & checked JS verdicts**, default, `--wide`, 4/4 `--probe-gates`, **4/4 `--probe-core`** in **both TypeScript and checked JavaScript**, and **live `wasm-to-typescript` federation** with Terrane `v0.5.0`. Adds mutable records & `old(...)` invariants (TS & JSDoc), bounded arrays/`List<i32\|i64>` & `buf(...)` fuzzing, mixed-width `i32`+`i64` arithmetic, and deterministic `budget` stage (`- Steps:`/`- Operations:`). CI passes 99/99 tests. [Conformance](https://github.com/bradwestness/portafilter/blob/v0.3.0/docs/core-conformance.md) · CI path filtering: PR #18. | **Full Core 0.2 + TS/JS 0.1 coverage across mandatory stages, mutable records, bounded arrays, mixed-width ints, budgets, and live `.wasm` federation.** Optional `coverage`/`mutation` stages not yet implemented. |

## Shared execution evidence

All rows below target frozen `verifiedmark-core/0.2` and `verifiedmark-report/0.2`
using the pinned VerifiedMark `v0.2.4` corpus
(`a025b2b819ebeb2fa2d747ce01bcbe3bc9378dea`). Every emitted JSON report was
validated with `verifiedmark validate-report` (compatible with both `0.2` and `0.3`
reference validators).

| Profile ID | Structural & profile vectors | Boundary & `--wide` (`2^53+1`) on installed CLI | `--probe-gates` on installed CLI | `--probe-core` on installed CLI | CI & Release evidence |
| --- | --- | --- | --- | --- | --- |
| `verifiedmark-wasm/0.2` (frozen; `0.3` draft on `main`) | Frozen Core + Wasm fixtures | Pass | Pass (4/4) | **Pass (4/4)** (checked overflow `proof` `i64::MAX` + matching/wrong/unexpected-pass `## Expect Failure`) | [Terrane CI](https://github.com/bradwestness/terrane/actions/runs/50455561956) · [Site](https://github.com/bradwestness/terrane/actions/runs/50455561968) · [Release](https://github.com/bradwestness/terrane/actions/runs/50456792673) |
| `verifiedmark-dotnet/0.2` (frozen; `0.3` draft on `main`) | Frozen Core + .NET fixtures | Pass | Pass (4/4) | **Pass (4/4)** (checked overflow `proof` + matching/wrong/unexpected-pass `## Expect Failure`) | [Floorplan CI](https://github.com/bradwestness/Floorplan/actions/runs/50452946999) · [Site](https://github.com/bradwestness/Floorplan/actions/runs/50452946982) · [Release](https://github.com/bradwestness/Floorplan/actions/runs/50453613462) |
| `verifiedmark-rust/0.2` (frozen) | Frozen Core + Rust fixtures | Pass | Pass (4/4) | **Pass (4/4)** (+ `--coverage` & `--mutation` 100% gate pass) | [Plimsoll CI](https://github.com/bradwestness/plimsoll/actions/runs/50451245746) · [Site](https://github.com/bradwestness/plimsoll/actions/runs/50451245781) · [Release](https://github.com/bradwestness/plimsoll/actions/runs/50451412455) |
| `verifiedmark-python/0.1` (frozen) | Frozen Core + 15/15 Python verdicts | Pass | Pass (4/4) | **Pass (4/4)** (+ `--min-coverage` & `--min-mutation` + `.wasm` executor) | [Antivenin CI](https://github.com/bradwestness/antivenin/actions/runs/50450557297) · [Site](https://github.com/bradwestness/antivenin/actions/runs/50450557239) · [Release](https://github.com/bradwestness/antivenin/actions/runs/50450695645) |
| `verifiedmark-go/0.1` (frozen) | Frozen Core + 10/10 Go verdicts | Pass | Pass (4/4) | **Pass (4/4)** (checked overflow `proof` + matching/wrong/unexpected-pass `## Expect Failure`) | [Storeypole CI](https://github.com/bradwestness/storeypole/actions/runs/50451132147) · [Site](https://github.com/bradwestness/storeypole/actions/runs/50451132157) · [Release](https://github.com/bradwestness/storeypole/actions/runs/50451248253) |
| `verifiedmark-ts/0.1` (frozen) | Frozen Core + 8/8 TS & checked JS verdicts | Pass (TS + JS) | Pass (TS + JS, 4/4) | **Pass (TS + JS, 4/4)** (checked overflow `proof` + matching/wrong/unexpected-pass `## Expect Failure`) | [Portafilter CI](https://github.com/bradwestness/portafilter/actions/runs/50452010321) · [Site](https://github.com/bradwestness/portafilter/actions/runs/50452010364) · [JSR Publish](https://github.com/bradwestness/portafilter/actions/runs/50452439781) |

### Live Wasm-to-TypeScript federation evidence

Running `scripts/check-shared-execution.py wasm-to-typescript` with the
publicly installed **Terrane `v0.5.0`** Linux binary and **Portafilter
`v0.3.0`** from JSR passes end-to-end:

- Terrane `v0.5.0` proves the Wasm producer and compiles the import-free `.wasm`
  module.
- Portafilter `v0.3.0` proves and executes the TypeScript consumer above `2^53`
  using the attested receipt, and rejects a missing receipt, mutated spec bytes,
  and a substituted `.wasm` artifact of the same ABI at `dependencies`.

In addition, **Antivenin `v0.3.0`** and **Storeypole `v0.3.0`** now ship
zero-dependency pure-Python and pure-Go WebAssembly 1.0 executors validating
`extensions.artifact_digests` against compiled `.wasm` binaries for cross-profile
federation.

[Federation fixture](https://github.com/bradwestness/verifiedmark/tree/v0.2.4/conformance/execution/wasm-to-typescript)

## Core 0.3 & Report 0.3 dogfooding readiness

All six reference verifiers have now dogfooded `verifiedmark-core/0.3`,
`verifiedmark-report/0.3` (`evidence[]`), and all six updated draft profile IDs
on `main` against the shared `--probe-03` suite (11/11 checks per profile:
`evidence[]`, `#43` 1-run fuzz, `#70` `let` bindings in `#### Simulate`,
`#45` explicit sequence participant resolution, and `#67` HTTP request count
parsing) plus native runtime tests for `#67` scoped HTTP counts and `#68`
modeled `fails with "<fault>"`:

| Verifier | Draft profile ID | `0.3` Dogfood PR & `main` SHA | `--probe-03` (11/11) & CI |
| --- | --- | --- | --- |
| **Terrane** | `verifiedmark-wasm/0.3` | [PR #222](https://github.com/bradwestness/terrane/pull/222) (`e64dccf`) | PASS (CI green; `Stage 2 == Stage 3` & zero-Rust `terrane-native` `s1 == s2` bit-exact) |
| **Floorplan** | `verifiedmark-dotnet/0.3` | [PR #53](https://github.com/bradwestness/Floorplan/pull/53) (`344e697`) | PASS (CI & CodeQL green; 622/622 tests on `net10.0`+`net11.0`, >90% line coverage) |
| **Plimsoll** | `verifiedmark-rust/0.3` | [PR #37](https://github.com/bradwestness/plimsoll/pull/37) (`41cee22`) | PASS (CI green; 145 files <= 500 lines; full `cargo test --workspace`) |
| **Antivenin** | `verifiedmark-python/0.2` | [PR #37](https://github.com/bradwestness/antivenin/pull/37) (`f079e13`) | PASS (Python 3.10 & 3.14 CI green; 270 pytest + 54 Core + 15 Python verdicts) |
| **Storeypole** | `verifiedmark-go/0.2` | [PR #19](https://github.com/bradwestness/storeypole/pull/19) (`212a44c`) | PASS (CI green; 10/10 Go verdicts; `golangci-lint` 0 issues; `go test -race`) |
| **Portafilter** | `verifiedmark-ts/0.2` | [PR #21](https://github.com/bradwestness/portafilter/pull/21) (`39cfbac`) | PASS on **both TS & checked JS** (CI & package install green; 104/104 tests) |

**Live `0.3` `evidence[]` cross-profile federation verified:** Running
`scripts/check-shared-execution.py wasm-to-typescript` against `main` (`2faeae7`)
with **Terrane `e64dccf`** and **Portafilter `39cfbac`** passed end-to-end —
proving and executing `native.wasm` above `2^53` via `verifiedmark-report/0.3`
`evidence[]` (`abi: "wasm-core-v1"`) and failing closed at `dependencies` on
missing receipts, `eligible: false`, incompatible `effective_policy.overflow`,
stale spec bytes, tampered `checked_inputs` source bytes, and substituted
`.wasm` artifact bytes. All ergonomic snags surfaced across the six verifiers
were resolved upstream in [PR #89](https://github.com/bradwestness/verifiedmark/pull/89)
(`2faeae7`).

## Coordinating tags

1. Choose a frozen Core tag and matching profile revisions, pin the exact
   fixture revision in CI, and fail when required inputs are missing.
2. Run mandatory Core and profile cases, validate emitted CLI reports with the
   reference validator, and exercise both positive and negative cases through
   the tool's public CLI.
3. Cut tags in dependency order (upstream spec/corpus first, then verifiers),
   publish via each repository's normal release workflow, smoke-test the
   installed public artifact in a clean environment, and record exact coverage
   and remaining notes here.

Use the [versioning policy](https://github.com/bradwestness/verifiedmark/blob/main/VERSIONING.md)
for freezes and schema changes.
