# Reference implementations and release readiness

The goal is a tagged reference verifier for every canonical profile. Each
verifier enforces the same applicable Core guarantees and the rules of its
profile. The CLI, source bindings, host adapters, native test integration, and
package distribution fit each ecosystem.

Core `0.3` requires sections 2–12 for a full claim. Its pipeline makes coverage
and mutation testing optional. Resource ceilings apply where the profile
defines them and the spec declares them. MCP is an optional integration.
Unsupported mandatory behavior remains a conformance gap even when a tool
rejects it correctly. A proposed exception to a mandatory rule belongs in the
versioned spec before it can be counted as out of scope.
[Core conformance and pipeline](https://github.com/bradwestness/verifiedmark/blob/v0.3.0/SPEC.md#1-conformance--terminology)

## Frozen `v0.3.0` coordinated release baseline

**VerifiedMark `v0.3.0`** (`ba12cc5e6ac998ab6c8b5eb27753b5fff56a3025`) freezes
`verifiedmark-core/0.3`, append-only `v0.3` JSON Schemas
(`verifiedmark-report/0.3`, `verifiedmark-ast/0.3`,
`verifiedmark-oracle-mcp/0.3`), and all six canonical ecosystem profiles:

- `verifiedmark-wasm/0.3` (frozen at `v0.3.0`)
- `verifiedmark-dotnet/0.3` (frozen at `v0.3.0`)
- `verifiedmark-rust/0.3` (frozen at `v0.3.0`)
- `verifiedmark-python/0.2` (frozen at `v0.3.0`, 15 executable verdicts)
- `verifiedmark-go/0.2` (frozen at `v0.3.0`, 10 executable verdicts)
- `verifiedmark-ts/0.2` (frozen at `v0.3.0`, 8 TypeScript and checked JavaScript verdicts)

[VerifiedMark v0.3.0 release](https://github.com/bradwestness/verifiedmark/releases/tag/v0.3.0) ·
[PyPI `verifiedmark==0.3.0`](https://pypi.org/project/verifiedmark/0.3.0/) ·
[Version registry](https://github.com/bradwestness/verifiedmark/blob/v0.3.0/versions.json) ·
*(Prior `0.2` frozen baseline preserved at [`v0.2.4`](https://github.com/bradwestness/verifiedmark/releases/tag/v0.2.4).)*

Every tool tag and public package below was verified on 2026-12-19 in a clean
environment against frozen VerifiedMark `v0.3.0`
(`ba12cc5e6ac998ab6c8b5eb27753b5fff56a3025`). All six verifiers pass default,
`--wide` (`2^53+1`), 4/4 `--probe-gates`, 4/4 `--probe-core`, and **11/11
`--probe-03`** (`verifiedmark-report/0.3` `evidence[]`, `#43` 1-run fuzz, `#70`
`let` in `#### Simulate`, `#45` sequence participant resolution, `#67` HTTP
count parsing) plus native runtime tests for `#67` scoped HTTP counts and `#68`
modeled `fails with "<fault>"`.

| Profile / verifier | Tool tag, commit, and distribution | Clean public install & CI evidence | Notes / optional stages |
| --- | --- | --- | --- |
| Wasm / Terrane | [`v0.6.0`](https://github.com/bradwestness/terrane/releases/tag/v0.6.0) (`09740b1`) · GitHub Releases (9 assets + `SHA256SUMS.txt`) | Clean tarball install (`SHA256SUMS.txt` OK, `terrane 0.6.0` & `terrane-native 0.6.0`) passes default, `--wide`, 4/4 `--probe-gates`, 4/4 `--probe-core`, **11/11 `--probe-03`**, and **live `v0.3.0` `evidence[]` federation** with Portafilter `v0.4.0`. Bit-exact `Stage 2 == Stage 3` and zero-Rust `terrane-native` `s1 == s2`, invocation-only Wasm fuel (`#57`), all 8 Core §6.3 string predicates. | Zero-Wasmtime `terrane-native` intentionally fails closed at `dependencies` on `## Implements` behavioral subtyping (fully supported in `terrane` / `cli.wasm`). Optional `coverage`/`mutation` not implemented. |
| .NET / Floorplan | [`v0.8.0`](https://github.com/bradwestness/Floorplan/releases/tag/v0.8.0) (`a90d1a8`) · [NuGet `Floorplan.Tool 0.8.0`](https://www.nuget.org/packages/Floorplan.Tool/0.8.0) (4 packages) | Clean `dotnet tool install Floorplan.Tool --version 0.8.0` (`floorplan 0.8.0`) passes default, `--wide`, 4/4 `--probe-gates`, 4/4 `--probe-core`, and **11/11 `--probe-03`**. CI passes 622/622 `Floorplan.Tests` (`net10.0` + `net11.0`, >90% coverage), `evidence[]` foreign axioms + `--attestations`, mutable record/class `## Invariants`, and pure read-only byte sequences (`FP0003`). | Executable foreign ABIs (e.g., Wasm/FFI) remain outside `.NET 0.3`; proof-only assume-guarantee axioms are fully verified. |
| Rust / Plimsoll | [`v0.7.0`](https://github.com/bradwestness/plimsoll/releases/tag/v0.7.0) (`3dc0b8a`) · [crates.io `cargo-plimsoll 0.7.0`](https://crates.io/crates/cargo-plimsoll/0.7.0) (4 crates) | Clean `cargo install --locked cargo-plimsoll --version 0.7.0` passes default, `--wide`, 4/4 `--probe-gates`, 4/4 `--probe-core`, and **11/11 `--probe-03`**, plus opt-in `--coverage` & `--mutation` completeness gates (`SPEC.md` §12). [Conformance](https://github.com/bradwestness/plimsoll/blob/v0.7.0/CONFORMANCE.md) | **Full Core 0.3 + Rust 0.3 coverage across all mandatory and optional stages (`parse`–`mutation`).** |
| Python / Antivenin | [`v0.4.0`](https://github.com/bradwestness/antivenin/releases/tag/v0.4.0) (`a5180fe`) · [PyPI `antivenin 0.4.0`](https://pypi.org/project/antivenin/0.4.0/) | Clean `uv pip install antivenin==0.4.0` (resolving `verifiedmark==0.3.0`) passes default, `--wide`, 4/4 `--probe-gates`, 4/4 `--probe-core`, **11/11 `--probe-03`**, 15/15 Python verdicts, 54 Core structural checks, and `verifiedmark validate-report`. Includes zero-dep pure-Python Wasm 1.0 executor (`wasm-core-v1`) and `--min-coverage`/`--min-mutation` gates; 270 pytest tests on Python 3.10 & 3.14. [Conformance](https://github.com/bradwestness/antivenin/blob/v0.4.0/CONFORMANCE.md) | **Full Core 0.3 + Python 0.2 coverage across all mandatory and optional stages, including executable `.wasm` federation.** |
| Go / Storeypole | [`v0.4.0`](https://github.com/bradwestness/storeypole/releases/tag/v0.4.0) (`ffc00ea`) · [`pkg.go.dev` `v0.4.0`](https://pkg.go.dev/github.com/bradwestness/storeypole/cmd/storeypole@v0.4.0) | Clean `go install ...@v0.4.0` via `proxy.golang.org` passes **10/10 frozen Go 0.2 verdicts**, default, `--wide`, 4/4 `--probe-gates`, 4/4 `--probe-core`, and **11/11 `--probe-03`**. Covers all 9 Core capabilities (`pure` through `net` & `async`), zero-dep pure-Go Wasm 1.0 executor (`wasm-core-v1`), `golangci-lint` 0 issues, `go test -race`. [Conformance](https://github.com/bradwestness/storeypole/blob/v0.4.0/CONFORMANCE.md) | **Full Core 0.3 + Go 0.2 coverage across all 9 Core capabilities and executable `.wasm` federation.** Optional `coverage`/`mutation` not implemented. |
| TypeScript & JS / Portafilter | [`v0.4.0`](https://github.com/bradwestness/portafilter/releases/tag/v0.4.0) (`0e941c5`) · [JSR `@bradwestness/portafilter@0.4.0`](https://jsr.io/@bradwestness/portafilter@0.4.0) | Clean JSR install passes **8/8 frozen TS & checked JS verdicts**, default, `--wide`, 4/4 `--probe-gates`, 4/4 `--probe-core`, **11/11 `--probe-03` in both TypeScript and checked JavaScript**, and **live `v0.3.0` `evidence[]` federation** with Terrane `v0.6.0`. Covers mutable records & `old(...)`, bounded arrays & `buf(...)`, mixed-width `i32`+`i64`, and deterministic `budget` ceilings; 104/104 tests. [Conformance](https://github.com/bradwestness/portafilter/blob/v0.4.0/docs/core-conformance.md) | **Full Core 0.3 + TS/JS 0.2 coverage across mandatory stages, budgets, and live `.wasm` federation.** Optional `coverage`/`mutation` not implemented. |

## Shared execution & CI evidence (`v0.3.0`)

All rows below were executed on publicly installed release artifacts against
frozen VerifiedMark `v0.3.0` (`ba12cc5e6ac998ab6c8b5eb27753b5fff56a3025`) with
emitted `verifiedmark-report/0.3` JSON validated by `verifiedmark==0.3.0`.

| Profile ID | Structural & profile vectors | Boundary & `--wide` (`2^53+1`) | `--probe-gates` & `--probe-core` | `--probe-03` (11/11) | CI, Site & Release runs |
| --- | --- | --- | --- | --- | --- |
| `verifiedmark-wasm/0.3` (frozen) | Core 0.3 + Wasm fixtures | Pass | Pass (4/4 + 4/4) | **Pass (11/11)** | [CI](https://github.com/bradwestness/terrane/actions/runs/50537913735) · [Site](https://github.com/bradwestness/terrane/actions/runs/50537913761) · [Release](https://github.com/bradwestness/terrane/actions/runs/50541441922) |
| `verifiedmark-dotnet/0.3` (frozen) | Core 0.3 + .NET fixtures | Pass | Pass (4/4 + 4/4) | **Pass (11/11)** | [CI](https://github.com/bradwestness/Floorplan/actions/runs/50536247440) · [Site](https://github.com/bradwestness/Floorplan/actions/runs/50536247405) · [Release](https://github.com/bradwestness/Floorplan/actions/runs/50536988684) |
| `verifiedmark-rust/0.3` (frozen) | Core 0.3 + Rust fixtures | Pass | Pass (4/4 + 4/4) | **Pass (11/11)** | [CI](https://github.com/bradwestness/plimsoll/actions/runs/50535677346) · [Site](https://github.com/bradwestness/plimsoll/actions/runs/50535677285) · [Release](https://github.com/bradwestness/plimsoll/actions/runs/50535913605) |
| `verifiedmark-python/0.2` (frozen) | Core 0.3 + 15/15 Python verdicts | Pass | Pass (4/4 + 4/4) | **Pass (11/11)** | [CI](https://github.com/bradwestness/antivenin/actions/runs/50535682022) · [Site](https://github.com/bradwestness/antivenin/actions/runs/50535682025) · [Release](https://github.com/bradwestness/antivenin/actions/runs/50535826396) |
| `verifiedmark-go/0.2` (frozen) | Core 0.3 + 10/10 Go verdicts | Pass | Pass (4/4 + 4/4) | **Pass (11/11)** | [CI](https://github.com/bradwestness/storeypole/actions/runs/50535643133) · [Site](https://github.com/bradwestness/storeypole/actions/runs/50535643194) · [Release](https://github.com/bradwestness/storeypole/actions/runs/50535776285) |
| `verifiedmark-ts/0.2` (frozen) | Core 0.3 + 8/8 TS & checked JS verdicts | Pass (TS + JS) | Pass (TS + JS, 4/4 + 4/4) | **Pass (TS + JS, 11/11 each)** | [CI](https://github.com/bradwestness/portafilter/actions/runs/50536274802) · [Site](https://github.com/bradwestness/portafilter/actions/runs/50536274903) · [JSR Publish](https://github.com/bradwestness/portafilter/actions/runs/50536830816) |

### Live `v0.3.0` `evidence[]` Wasm-to-TypeScript federation

Running `scripts/check-shared-execution.py wasm-to-typescript` against frozen
`v0.3.0` with the publicly released **Terrane `v0.6.0`** Linux tarball
(`SHA256SUMS.txt` verified) and **Portafilter `v0.4.0`** installed from JSR
passes end-to-end:

- Terrane `v0.6.0` proves `native.trn.v.md`, emits `verifiedmark-report/0.3`
  with `evidence[]` (`effective_policy`, `checked_inputs`, `eligible: true`),
  and compiles `native.wasm` (`abi: "wasm-core-v1"`).
- Portafilter `v0.4.0` validates `evidence[]`, proves and executes the imported
  `.wasm` function above `2^53` (`9007199254740993 -> 9007199254740994`), and
  fails closed at `dependencies` on missing receipts, `eligible: false`,
  incompatible `effective_policy.overflow`, stale spec bytes, tampered
  `checked_inputs` source bytes, and substituted `.wasm` artifact bytes.

[Federation fixture](https://github.com/bradwestness/verifiedmark/tree/v0.3.0/conformance/execution/wasm-to-typescript)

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
