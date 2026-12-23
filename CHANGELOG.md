# Changelog

All notable changes to the VerifiedMark specification and conformance corpus will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0/).

## [Unreleased]

## [0.5.0] - 2026-12-22

### Added
- **Frozen VerifiedMark `0.5` Release (`verifiedmark-core/0.5`, `verifiedmark-report/0.5`, `verifiedmark-ast/0.5`, `verifiedmark-oracle-mcp/0.5`, `verifiedmark-wasm/0.5`, `verifiedmark-dotnet/0.5`, `verifiedmark-rust/0.5`, `verifiedmark-python/0.4`, `verifiedmark-go/0.4`, `verifiedmark-ts/0.4`):**
  - **Full-Count Verification Invariant (`SPEC.md` §12):** Normatively requires generated obligations == proved obligations, declared executable checks == executed checks, and fail-closed rejection on unhandled forms.
  - **No Silent Prose & Explicit `- Unchecked: \`<reason>\`` (`SPEC.md` §6.1, `ast.v0.5.schema.json`):** Every `## Behavior` export must carry at least one postcondition, executable check/diagram, or explicit backtick-delimited `- Unchecked: \`<reason>\`` opt-out (rejected on `## Interface`/`## Tests` and on empty/duplicate directives).
  - **Balanced `bool` Coverage & Stage 10 `vacuity` Stub Check (`SPEC.md` §6.5, §12, `verify-report.v0.5.schema.json`):** Requires concrete-only `bool` exports to cover both `true` and `false`, adds canonical pipeline stage `vacuity` (with `witness.kind: "vacuity"`, `summary.stub_checks`, and `summary.unchecked_exports`) refuting trivial constant return stubs (`true`/`false`/`0`/`""`).
  - **Richer Contract Primitives (`SPEC.md` §6.3):** Added `exists(i, lo, hi, body)`, `count(i, lo, hi, body)`, and `permutation(a, b)` with parse-time arity/binder validation.
  - **Must-Reject WebAssembly Soundness Corpus & `--probe-05` (`conformance/profile-invalid/wasm/`, `conformance/wasm-verdicts.json`, `scripts/check-shared-execution.py`):** Added must-reject Wasm soundness fixtures, new Core `0.5` valid/invalid & `v0.5` report fixtures, and `--probe-05` shared execution verification across all six profiles.

## [0.4.0] - 2026-12-21

### Added
- **Frozen VerifiedMark `0.4` Release (`verifiedmark-core/0.4`, `verifiedmark-report/0.4`, `verifiedmark-ast/0.4`, `verifiedmark-oracle-mcp/0.4`, `verifiedmark-wasm/0.4`, `verifiedmark-dotnet/0.4`, `verifiedmark-rust/0.4`, `verifiedmark-python/0.3`, `verifiedmark-go/0.3`, `verifiedmark-ts/0.3`):**
  - **Dedicated `proc` Capability (`SPEC.md` §4.2, `profiles/*.md`, #94):** Added `proc` as a canonical Core capability for subprocess spawning and control, distinct from `fs`, with native bindings documented across all six canonical ecosystem profiles.
  - **Portable `stdin` & `stderr` Assertions (`SPEC.md` §8.1–§8.3, #93):** Added optional `stdin` and `stderr` columns/bindings in inline example tables and `#### Case`, plus `Given stdin = <bytes>` and `Then stderr ==/contains <bytes>` in `#### Scenario:`.
  - **Rich `#### Case` Field & Post-Call Mutation Assertions (`SPEC.md` §8.2, #95):** Standardized `returns.<field>` structural assertions (mutually exclusive with bare `returns`) and `after <param>[.<field>]` post-call `mut` parameter assertions.
  - **Extended `#### Scenario:` Virtual Host Fixtures (`SPEC.md` §8.3, #96):** Added `fs dir "<path>"` directory setup/assertions, `proc "<cmd>"` subprocess transcript stubbing and call-count assertions, and inbound `http request` / `http response` assertions.
  - **Tightened `## Invariants` & `## Expect Failure` Stage Validation (`SPEC.md` §5.3, §11, #97):** Clarified loop/cross-module preservation rules for `## Invariants` and enforced strict parse-time validation of `## Expect Failure` `- Stage:` values against canonical Core stages.
  - **Append-Only `v0.4` JSON Schemas, Conformance Fixtures & `--probe-04` (`schemas/*.v0.4.schema.json`, `conformance/`, `scripts/check-shared-execution.py`):** Added immutable `v0.4` schemas (leaving `v0.1`–`v0.3` schemas untouched), backward-compatible `0.2`/`0.3`/`0.4` report validation, new valid/invalid Core (`13`, `30`–`34`) and `v0.4` report fixtures, and `--probe-04` shared CLI verification checks.

## [0.3.0] - 2026-12-19

### Added
- **Frozen VerifiedMark `0.3` Release (`verifiedmark-core/0.3`, `verifiedmark-report/0.3`, `verifiedmark-ast/0.3`, `verifiedmark-oracle-mcp/0.3`, `verifiedmark-wasm/0.3`, `verifiedmark-dotnet/0.3`, `verifiedmark-rust/0.3`, `verifiedmark-python/0.2`, `verifiedmark-go/0.2`, `verifiedmark-ts/0.2`):**
  - **Structured Federation Evidence (`SPEC.md` §10.4, `ORACLE.md` §1.3, `schemas/verify-report.v0.3.schema.json`, #42, #50):** Added optional per-subject `evidence[]` records binding `spec`, `spec_digest`, `core`, `profile`, resolved `effective_policy`, `checked_inputs`, optional executable `artifact` (`{ path, digest, abi }`), and `eligible`, separating proof-only imports from executable artifact linking while keeping all published `v0.1`/`v0.2` schemas strictly immutable.
  - **Deterministic Execution & Observation (`SPEC.md` §8.3–§8.5, §9.2, #43, #45, #67, #68, #70):**
    - Require at least two runs in `#### Fuzz` when any standard generator has distinct lower and upper bounds after constant substitution (`#43`).
    - Add scoped HTTP request count assertions (`http <METHOD> "<url>" was called <N> times [in last call]`, `#67`) and modeled invocation failure assertions (`fails with "<fault>"`, `#68`) in `#### Scenario:`.
    - Add immutable `let <ident> = <expr>` result bindings inside `#### Simulate` (`#70`).
    - Formalize explicit multi-receiver module bindings via Mermaid `participant <Alias> as <workspace/module>` in `## Sequence` (`#45`).
  - **WebAssembly Profile `0.3` Draft (`profiles/wasm.md` §3, #57, #58):** Defined invocation-only Wasm `Fuel` metering (excluding linear-memory static data-segment initialization) and explicitly documented source-size/nesting checks as tool-level policy outside Core and `verifiedmark-wasm`.
  - **.NET Profile `0.3` Draft (`profiles/dotnet.md` §2.3, §4.4):** Promoted explicit spec-driven visibility rules for paired C# modules (defaulting unlisted `public` members to fail at `export`, documenting allowed `internal`/private/state-machine helper patterns).
  - **All Six Canonical Profiles on Core `0.3` Draft (`profiles/{rust,python,go,typescript}.md`, `scripts/check-shared-execution.py`):** Aligned `verifiedmark-rust/0.3`, `verifiedmark-python/0.2`, `verifiedmark-go/0.2` (promoting modeled `net`/`async` virtual-host bindings, `.wasm` ABI, and `## Expect Failure` on `## Behavior`), and `verifiedmark-ts/0.2` (promoting mutable records/`old(...)`, bounded arrays/`buf(...)`, mixed-width `i32`+`i64`, and `budget` ceilings) onto `verifiedmark-core/0.3` and `verifiedmark-report/0.3`; added `--probe-03` and `verifiedmark-report/0.3` `evidence[]` federation checks (`wasm-to-typescript`, `wasm-to-python`, `wasm-to-go`) to `scripts/check-shared-execution.py`.
  - **Core `0.3` Dogfooding Refinements (`SPEC.md`, `ORACLE.md`, `profiles/*.md`, `conformance/`, `src/verifiedmark/`, `scripts/check-shared-execution.py`):** Standardized canonical WebAssembly federation ABI `wasm-core-v1`, clarified `## Constants` document-order independence, mid-scenario `- Given` re-stubbing, `#### Simulate` `let`-before-properties ordering, optional/LIFO Mermaid sequence return arrows and external caller display labels, `effective_policy.permissions` `pure` equivalence & disjointness, `checked_inputs` path resolution, and per-profile `#68` fault-name mappings; fixed single-quoted URL support in `HTTP_CALLED_COUNT_RE`, normalized H1 module-path titles and `returns == true` in `0.3` fixtures, and separated artifact substitution from source tampering in `run_federation`.
  - **Reference Parser & Conformance Corpus (`src/verifiedmark/`, `conformance/`):** Added Core `0.3` structural parsing, backward-compatible `v0.2`/`v0.3` report validation, new valid/invalid Core (`11`–`12`, `24`–`29`), `.NET` (`05`), and `v0.3` report fixtures while keeping frozen `rust/0.2`, `python/0.1`, `go/0.1`, and `typescript/0.1` profiles unchanged on `verifiedmark-core/0.2`.

## [0.2.4] - 2026-12-18

### Added
- Freeze `verifiedmark-go/0.1` (`profiles/go.md`) on `verifiedmark-core/0.2` with Go capability bindings, directory manifests, `Instructions` budgets, `(State, error)` state machines, modular cross-package imports, and expanded executable Go conformance vectors (10 verdicts verified with Storeypole).
- Freeze `verifiedmark-ts/0.1` (`profiles/typescript.md`) on `verifiedmark-core/0.2` for both TypeScript and checked JavaScript (`*.ts.v.md` / `*.js.v.md`), including portable BigInt simulations, JSDoc records and optionals, virtual-host ports, sequences, native tests, and expanded executable TS/JS conformance vectors (8 verdicts verified with Portafilter).
- Add `--probe-core` to `scripts/check-shared-execution.py` to test checked signed-64-bit overflow and `## Expect Failure` semantics across all six profiles, and land upstream design proposals (`proposals/`) for Core 0.3 federation evidence, deterministic execution, and `.NET 0.3` visibility.

### Fixed
- Allow refining and freezing `"draft"` profiles at their existing minor version in `scripts/check-version-policy.py` while keeping all `"frozen"` Core, profile, and schema surfaces strictly protected.

## [0.2.3] - 2026-12-18

### Added
- Add shared probes for concrete example failure, seeded simulation failure,
  and dependency gate ordering.
- Check exact signed integers above the JavaScript Number safe range.
- Add an executable Terrane-to-Portafilter fixture that checks proof and
  execution and rejects absent, stale, or mismatched artifact receipts.
- Add a Go profile vector for a typed nil pointer stored in an error interface.
- Probe visibility of unlisted native functions and record the installed
  reference-verifier releases and remaining conformance cases.

## [0.2.2] - 2026-12-18

### Added
- Add a shared proof, example, and counterexample fixture for all six profiles,
  plus a diagnostic probe for the Core 0.2 one-run fuzz boundary.
- Record the exact specification, fixture, CI, and installed-tool evidence for
  reference implementation coverage.
- Add a Python short-circuit optional guard and a checked JavaScript pair to
  the profile conformance corpus. Record TypeScript and JavaScript execution
  verdicts in the same format as the Go and Python vectors.
- Propose the draft TypeScript profile and add paired execution fixtures for Portafilter.
- Draft `verifiedmark-go/0.1` for Core `verifiedmark-core/0.2`. Define Go source binding, fixed-width values, error returns, and mutable receivers. Add executable Go vectors and reference CLI detection for `*.go.v.md`.

## [0.2.1] - 2026-12-18

### Added
- Release `verifiedmark-python/0.1` for Core `verifiedmark-core/0.2`, with native signatures, optional values, explicit ports, and shared conformance vectors. [Antivenin](https://github.com/bradwestness/antivenin) implements the Python profile and runs the Core 0.2.0 conformance audit.
- Specify literal module bindings, postponed annotations, bounded integer
  decoding from bytes, and record method name resolution in the Python
  profile. Add shared executable vectors for these rules.
- Document [Storeypole](https://storeypole.westness.cc/) for Go and [Portafilter](https://portafilter.westness.cc/) for JavaScript and TypeScript across the site and docs, including their draft profiles and partial Core 0.2 conformance.

### Changed
- Explain how inconclusive solver outcomes affect negative tests, how concrete
  examples outside `Given` affect mutation equivalence, and how Oracle clients
  discover supported optional arguments.
- Include negative profile fixtures and verdict manifests in the frozen profile
  version checks.

## [0.2.0] - 2026-12-17

### Added
- **VerifiedMark `0.2` Working Draft (`verifiedmark-core/0.2`, `0.2.0`):**
  - **Unified Refinement, `## Implements` & Single-Winner `## Bindings` (`SPEC.md` §10, #28):** Added `## Implements` for many-to-many behavioral subtyping on `## Behavior` specs (`Type : interface` or module-level `interface`), restricted `## Bindings` to single-winner default DI bindings (rejecting duplicate LHS interfaces and `## Implements` on `## Interface`/`## Tests`), and unified both under one behavioral subtyping relation (permissions ceiling, monotonic limits, signature parity, and SMT contract overlay).
  - **Wrapped-Return Invariants, `result` Scope & Modular-Call Soundness (`SPEC.md` §5.3, §6.2–§6.4, #29):** Required guarded exit `## Invariants` on `Option::Some(T)` / `T?` / `Result::Ok(T)` (symmetrically assumed by callers on the success branch), formally rejected bare `result` inside `- Given` and `- When` conditions (using `implies` / `=>` in `- Returns`), and added normative modular-call soundness rules (anti-circularity watermark, fail-closed recursion/cycle detection, and limits monotonicity).
  - **Portable String Predicates & SMT-LIB2 Length Soundness (`SPEC.md` §6.3, `profiles/*.md`, #24):** Added `is_empty`, `starts_with`, `ends_with`, `contains`, `is_ascii`, `is_ascii_printable`, `is_ascii_alphanumeric`, and strictly ASCII `has_control_chars` (`0x00..=0x1F`, `0x7F`) to Core, plus the normative Core string length & alphabet soundness rule (never conflate SMT-LIB2 code-point `(str.len s)` with host UTF-8 byte or UTF-16 code-unit length without proving equivalence, and fail closed on literals exceeding the solver alphabet such as `> U+2FFFF`).
  - **Multi-Language Workspace Federation (`SPEC.md` §10.4, #34):** Added `## Imports` for cross-profile sibling spec imports (`alias from path` or `path` with optional `(allow: ...)`), path-safety & workspace-root confinement, portable boundary types / profile ABI mappings, and fail-closed trust propagation (plus optional recursive `reports` aggregation in `verify-report.v0.2.schema.json`).
  - **Rust Profile `## Dependencies` & Trait-Binding Rules (`profiles/rust.md` §4.3, §6, #30):** Formalized `_crate.rs.v.md` `## Dependencies` ceilings (`Only`, `Allow`, `Deny`/`Forbid`, `Transitive`, per-crate capability ceilings, `Cargo.toml`/`[target.*.dependencies]`/`package =` normalization, excluding `[dev-dependencies]`, `Cargo.lock` auditing) and §6 trait-binding rules (`module::ConcreteType`, `Trait::method`, unused `_name` prefix matching, limits subtyping).
  - **Append-Only `v0.2` JSON Schemas & Report Validator (`schemas/*.v0.2.schema.json`, `ORACLE.md`, #32, #33, #34):** Added `verify-report.v0.2.schema.json` (optional `summary.branch_coverage` / `summary.mutation_completeness`, `coverage` / `mutation` stages & witness kinds, optional LSP diagnostic spans `file` / `column` / `end_line` / `end_column` in UTF-16 code units, and federated `reports`), `ast.v0.2.schema.json` (`implements`, `imports`, and `"bv"` overflow mode), and `oracle-mcp.v0.2.schema.json` while keeping all `v0.1` schemas immutable.
  - **Python Reference Parser & Conformance Corpus (`src/verifiedmark/`, `conformance/`):** Updated the zero-dependency reference parser, AST models, report validator, CLI, and unit tests to `0.2.0` (draft), and added valid/invalid Core (`09`–`10`, `15`–`18`), Rust (`04`), and report fixtures.

### Changed
- **Post-Port `0.2` Draft Polish (`SPEC.md`, `ORACLE.md`, `schemas/verify-report.v0.2.schema.json`, `src/verifiedmark/`):**
  - Aligned `ORACLE.md` §2 heading identifier to `verifiedmark-oracle-mcp/0.2` (matching `versions.json`).
  - Added optional top-level `digests` (`{ "<spec>": "sha256:<64 hex>" | "blake3:<64 hex>" }`) to `verify-report.v0.2.schema.json` and documented the `<spec>.verified.json` sidecar convention for `## Imports` attestation (`SPEC.md` §10.4, `ORACLE.md` §1.3).
  - Clarified default `Overflow` (`unbounded` in Core unless overridden by a Profile), emptiness-invariant `len(s)` comparisons (plus a non-normative note on tautological ASCII regex discharge for Z3 4.8.x), `result` / `result.<field>` scope in `- Given` / `- When`, wrapped-return invariants applying when modeled by the active Profile (failing closed otherwise), and rejection of unrecognized/removed capability tokens in `SPEC.md` §4.2 and `src/verifiedmark/parser.py`.
  - Removed redundant `old(...)` from `- When` pre-state guards in `conformance/profiles/rust/03_borrow_invariants_and_capabilities.rs.v.md`, added `conformance/invalid/23_removed_capability_alias.v.md` and `conformance/reports/invalid_digest_format.json`, and updated toolchain status rows in `EXTENSIONS.md` and `docs/Home.md`.
- **Editorial Terminology Alignment (`profiles/dotnet.md` §5.1, #35; `profiles/rust.md`):** Renamed `"Per-Slice Shell Capability Confinement"` to `"Per-Slice Capability Confinement"` and aligned lingering `"shell"` wording with VerifiedMark's uniform spec / service / capability terminology.
- **Cross-Document & Schema Deduplication (`SPEC.md`, `ORACLE.md`, `EXTENSIONS.md`, `profiles/*.md`, `schemas/*.v0.2.schema.json`):** Centralized Safe Relative Paths, String Literal Escapes, and Monotonic Narrowing in `SPEC.md`; pointed `SPEC.md §11`–`§12` to canonical stage and `ORACLE.md` report definitions instead of repeating them; trimmed repeated Core type/capability/string-predicate/FSM lists and `Known Implementations` footers from `profiles/*.md`; fixed stale `[FloorplanCore]`/`[FloorplanShell]` and toolchain `0.2` status entries in `EXTENSIONS.md`, `docs/Home.md`, and `docs/_Sidebar.md`; composed `reportStage` via `$ref` to `stage`, unified `branchCoverage` / `mutationCompleteness` into `$defs/completenessMetric` (`{ count, total }`, dropping redundant `percent`), removed top-level `witness` shorthand in favor of `diagnostics[].witness`, added `profile` regex to `ast.v0.2`, and shared `$defs/overflowMode` between `ast.v0.2` and `oracle-mcp.v0.2`.

### Removed
- **Breaking `0.2` Draft Canonicalizations (Single Spelling Per Construct):**
  - Removed permission directive aliases (`Allows:`, `Denies:`, `Forbid:`, `Forbids:` in Core and `Forbid:` in Rust `## Dependencies`) and capability aliases (`none`, `memory`, `i/o`, `console`, `time`, `random`, `filesystem`, `database`, `network`, `sockets`).
  - Removed `- Then \`<op> <rhs>\`` contract shorthand (use `- Returns \`result <op> <rhs>\``), `, then` alias on `- When`, `is(e, Variant)` functional duplicate, and symbolic logical operator aliases (`!`, `&&`, `||`, `=>`; use `not`, `and`, `or`, `implies`).
  - Promoted `bv` (per-operand declared-width bit-vector) into Core `## Limits` -> `Overflow: checked | unbounded | bv` and removed `SMT mode:`, `Arithmetic:`, `int`, `wrapping`, `bv32`, and `bv64`.
  - Removed `## States` H2 alias (use `## State Machine`), redundant Core type aliases (`float`, `text`, `str`, `()`), Wasm limit/type aliases (`Preset`, `Wasm`, `Binary size`, `Arena`, `Arena memory`, `Instructions`, `strict`, `default`, `compiler`, `list`, `buffer`), and `.NET` `Auth`/`Tenant` aliases (`anonymous`, `optional`).
  - Removed the unenforced Core Level 1 / Level 2 conformance-level split in favor of a single flat `verifiedmark-core/0.2` baseline (with `coverage` and `mutation` as the only optional pipeline stages, and fail-closed rejection for unimplemented constructs).
  - Updated `src/verifiedmark/` reference parser to strictly reject removed aliases and added invalid conformance fixtures `19`–`22` and `invalid_top_level_witness.json`.

## [0.1.0] - 2026-12-17

### Changed
- **Standardized `*.v.md` / `*.<ext>.v.md` Specification File Suffix:** Adopted `*.v.md` for VerifiedMark Core specifications and `*.<ext>.v.md` for ecosystem profiles (`*.cs.v.md`, `*.wasm.v.md`, `*.trn.v.md`, `_plate.trn.v.md`) so universal `**/*.v.md` globs cleanly distinguish VerifiedMark specifications from prose Markdown files (`README.md`, `CHANGELOG.md`, `AGENTS.md`). Renamed all conformance fixtures (`conformance/{valid,invalid}/*.v.md`, `conformance/profiles/dotnet/*.cs.v.md`, `conformance/profiles/wasm/*.wasm.v.md`) and updated `verifiedmark check` / `parse` to discover `*.v.md` and auto-detect profiles by suffix (`--profile auto`).

### Added
- **Versioning Policy, Version Manifest & CI Enforcement (`VERSIONING.md`, `versions.json`, `scripts/check-version-policy.py`):** Formalized independent versioning for Core (`verifiedmark-core/0.1`), canonical Profiles (`verifiedmark-wasm/0.1`, `verifiedmark-dotnet/0.1`, `verifiedmark-rust/0.1`), append-only JSON Schemas (`ast`, `verify-report`, `oracle-mcp`), and repository releases (`0.1.0`); added automated version-sync and profile doc-parity checks to `scripts/validate-conformance.py`, frozen-spec / immutable-schema / changelog enforcement to `scripts/check-version-policy.py` and `.github/workflows/ci.yml`, and froze the `v0.1.0` baseline.
- **Whitepaper Site & GitHub Wiki Sync for Rust Profile & Plimsoll:** Updated `site/index.html` (4-column architecture diagram, Rust Profile card, Ecosystem Verifiers list, References), `docs/Home.md`, `docs/_Sidebar.md`, `.github/workflows/publish-wiki.yml` (`Rust-Profile.md` + `Versioning.md`), `conformance/README.md`, `EXTENSIONS.md`, `README.md`, and `ROADMAP.md` to reflect the shipped Rust profile (`verifiedmark-rust/0.1`) and [Plimsoll](https://github.com/bradwestness/plimsoll).
- **Virtual Clock Control, Stateful `#### Simulate` Pre-State & `.NET` Fault-Injection Extensions:** Extended `SPEC.md` §8.3 and §8.5 with portable Core Level 2 virtual clock directives (`Given clock = "<rfc3339-utc>"`, `When advance_clock(<duration>)`), `Given fs["<path>"] is absent`, `Given http <METHOD> "<url>" -> timeout`, `Then stdout contains <bytes>`, Scenario string-escape rules, optional `- Given` pre-state bullets in `#### Simulate`, and strict `#### Simulate` seed-range/overflow/non-empty validation; documented Faultline-backed `- When crash` and `- Fault` chaos/durability extensions in `profiles/dotnet.md` §6; updated `schemas/ast.v0.1.schema.json`, `src/verifiedmark/`, and added Core (`08_clock_and_simulate.v.md`, `13_invalid_simulate_bounds.v.md`, `14_empty_simulate.v.md`) and `.NET` (`04_faultline_chaos_simulate.cs.v.md`) conformance fixtures.
- **`.NET / C# Profile (`verifiedmark-dotnet/0.1`) Shell Capability Confinement & Endpoint Auth/Tenant Directives:** Extended `profiles/dotnet.md` §5 with per-slice shell capability confinement (`Allow:`/`Only:`/`Deny:` enforced against capability-tagged host adapters) and optional ASP.NET Core endpoint directives (`- Auth: none | anonymous | authenticated | policy:<Name> | role:<Name>` and `- Tenant: none | optional | required`) verified statically on Minimal API / controller routes, plus conformance fixture `conformance/profiles/dotnet/03_shell_permissions_and_auth.cs.v.md`.
- **Canonical Rust Profile (`verifiedmark-rust/0.1`, `profiles/rust.md`):** Added the tool-agnostic Rust language profile (`*.rs.v.md` → `<name>.rs` paired modules with crate/directory-level `linguist-generated=true` diff collapsing) covering signed/unsigned integers, `usize`/`isize` pointer-width portability, `Option<T>` / `Result<T, E>` / payload enums, explicit `.checked_*`/`.saturating_*`/`.wrapping_*` arithmetic, panic-freedom (`- Panic: forbid`), `&mut` borrow invariants with `old(...)`, Rust-specific capabilities (`unsafe`, `env`, `process`, `threads`, and forbidding ambient `RandomState` `HashMap` under `pure`), and `Option<State>`/`Result<State, E>` FSM transitions. Added 3 Rust profile conformance fixtures under `conformance/profiles/rust/`, registered `.rs.v.md` + `Type::method(&mut self, ...)` + balanced generic/tuple signatures + `Overflow: bv`/`wrapping` in `src/verifiedmark/`, and listed [Plimsoll](https://github.com/bradwestness/plimsoll) as the implementing Rust toolchain.
- **Strict Permission & Overflow Directive Validation + Invalid Conformance Fixtures (`10`–`12`):** Clarified `SPEC.md` §4.1 and §7.1 to reject unknown, empty, or duplicate `- Overflow:` directives and duplicate/conflicting `- Only:` + `- Allow:` permission directives at parse time. Added `conformance/invalid/10_invalid_overflow_mode.v.md`, `11_duplicate_overflow_mode.v.md`, and `12_conflicting_permissions.v.md`, and aligned `src/verifiedmark/parser.py` with `Allows:`/`Denies:`/`Forbid:`/`Forbids:` aliases and multi-backtick capability lists.
- **Bitwise Contract Expression Operators (`<<`, `>>`, `&`, `^`, `|`):** Extended `SPEC.md` §6.3 with integer shift (`<<`, `>>`) and bitwise (`&`, `^`, `|`) operators positioned cleanly above comparisons (so `x & 1 == 0` and `(1 << result) == v` parse without parentheses traps) and added `conformance/valid/07_bitwise_contracts.v.md`.
- **Zero-Dependency Python Reference Core Parser, CLI & AST Schema (`src/verifiedmark/`, `schemas/ast.v0.1.schema.json`):** Added a pure-stdlib Python `>= 3.10` reference implementation of VerifiedMark Core `v0.1` (Level 1 & Level 2) with `verifiedmark check [--profile core|wasm|dotnet] [--json]`, `verifiedmark parse`, and `verifiedmark validate-report`, formal Draft 2020-12 AST schema `schemas/ast.v0.1.schema.json`, `unittest` suite (`tests/test_verifiedmark.py`), and unified `scripts/validate-conformance.py` on top of the reference package.
- **Canonical Verification Report JSON Schema & Optional MCP Agent Oracle (`ORACLE.md`, `schemas/`):** Added Draft 2020-12 JSON Schemas `schemas/verify-report.v0.1.schema.json` (normative for `SPEC.md` §12 CLI `--json` and oracle verification reports, diagnostics, and decoded counterexample/seed witnesses) and `schemas/oracle-mcp.v0.1.schema.json` (optional standard MCP tool catalog: `verifiedmark_verify`, `verifiedmark_prove_fn`, `verifiedmark_parse`, `verifiedmark_guide`), documented in `ORACLE.md`, validated with `conformance/reports/` fixtures in `scripts/validate-conformance.py`, and published live at `https://verifiedmark.westness.cc/schemas/`.
- **`.NET / C# Profile (`verifiedmark-dotnet/0.1`) `Nullable<T>` & Bit-Vector Alignment:** Extended `profiles/dotnet.md` with `Nullable<T>` scalarized SMT semantics (`HasValue`, `Value`, `null` equality, path-sensitive `.Value`/cast dereference safety obligations, short-circuit `??`, 3-valued `bool?` `&`/`|`, and nullable pattern matching), `decimal.Round` / ordinal `string` rules, and `Overflow: bv32` / `bv64` wrapping semantics, plus conformance fixture `conformance/profiles/dotnet/02_nullable_and_bitvec.md`.
- **Level 2 Soundness Clarifications & Invalid Conformance Fixtures (`07`–`09`):** Clarified `SPEC.md` §5.2 (`## Constants` forbids `result`, rejects duplicates, and defines parameter/field lexical precedence), §5.3 (`## Invariants` requires all non-constant/non-enum identifiers to resolve to declared fields and rejects empty/ambiguous target types), §6.3 (splits ordering `<`/`<=`/`>`/`>=` from non-chaining equality `==`/`!=` and specifies short-circuiting boolean operators), and §8.2 (universal `@file(...)` path safety across table cells and multi-reference lines). Added `conformance/invalid/07_result_constant_shadow.md`, `08_unsafe_table_file_fixture.md`, and `09_duplicate_constant.md` with matching checks in `scripts/validate-conformance.py`.
- **Multi-Step Stateful Scenarios, Outbound HTTP Assertions & Single-Quoted Strings:** Extended `SPEC.md` (Section 8.1 and 8.3) and `conformance/valid/06_stateful_scenarios.md` with single-quoted UTF-8 string literals (`'{"id":"ord1"}'` requiring no `\"` escapes for JSON/HTML), multi-step `When` / `Then` chains sharing a single virtual host transaction inside `#### Scenario:`, and outbound HTTP call assertions (`http METHOD "url" was called`, `was called with <bytes>`, and `was not called`).
- **Stateful Host Scenarios (`#### Scenario:`) & Spec-Only Interfaces / Compile-Time DI (`## Interface` & `## Bindings`):** Added declarative virtual-host setup/post-state scenarios (`Given db/fs/http/seed`, `When fn(...)`, `Then returns/stdout/db/fs`) and contract-only `## Interface` specs wired via manifest `## Bindings` (with behavioral subtyping proofs) to `SPEC.md` (Core Level 2), `Then status == <code>` to `profiles/wasm.md`, and matching valid/invalid conformance fixtures.
- **Academic Whitepaper Site (`https://verifiedmark.westness.cc/`) & Automated GitHub Wiki Sync:** Added a stationery and crimson wax-seal academic whitepaper site (`site/index.html`, `site/styles.css`, `site/robots.txt`, `site/sitemap.xml`) deployed via `.github/workflows/publish-docs.yml` (custom domain `CNAME: verifiedmark.westness.cc`) alongside single-source GitHub Wiki publishing (`docs/`, `.github/workflows/publish-wiki.yml`).
- **Canonical Ecosystem Profiles (`profiles/wasm.md`, `profiles/dotnet.md`):** Added tool-agnostic canonical language/runtime profiles (`verifiedmark-wasm/0.1` and `verifiedmark-dotnet/0.1`) with profile conformance fixtures under `conformance/profiles/{wasm,dotnet}/` and updated `EXTENSIONS.md` to separate canonical ecosystem profiles from tool-specific implementation guides.
- **VerifiedMark Core v0.1 (`SPEC.md`):** Initial normative RFC 2119 specification unifying shared constructs across Terrane (`*.trn.md`) and Floorplan (`*.cs.md`), including Core Level 1 and Level 2 conformance tiers, `## Permissions`, `## Limits` (`Overflow: checked | unbounded`), `## Constants`, `## Invariants`, `## Behavior` (`Given`/`When`/`Returns` + expression precedence & built-ins), inline GFM example tables, `#### Case` + `@file`, `#### Fuzz`, `#### Simulate`, executable Mermaid diagrams (`#### State Machine` + `## State Machine` / `## States`, `## Sequence`, `## Topology`), `## Tests` + `## Expect Failure`, and the diagnostic/witness JSON contract.
- **Profile & Extension Framework (`EXTENSIONS.md`):** Formalized profile identifiers, `*.<ext>.md` file discovery, the 5 permitted extension points, and the 6 non-negotiable Core soundness invariants.
- **Conformance Suite (`conformance/` & `scripts/validate-conformance.py`):** Added initial valid and invalid VerifiedMark Core v0.1 fixtures plus zero-dependency CI validation.
- **Brand Asset (`assets/seal.svg`):** Added the crimson wax seal VerifiedMark emblem.
