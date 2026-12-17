# VerifiedMark Profile & Extension Guide (`v0.2`)

**Status:** Working Draft `v0.2`  
**Core Reference:** [`SPEC.md`](./SPEC.md) (`verifiedmark-core/0.2`)  
**Versioning Policy:** [`VERSIONING.md`](./VERSIONING.md)

VerifiedMark uses a clean two-layer extension architecture:

1. **Canonical Language & Runtime Profiles (`profiles/` in this repository):** Tool-agnostic extensions defining portable spec types, semantics, and sections for an entire ecosystem (for example, `verifiedmark-wasm/0.2` for WebAssembly, `verifiedmark-dotnet/0.2` for .NET / C#, and `verifiedmark-rust/0.2` for Rust, with future profiles for TypeScript, Python, and Go). Keeping language profiles canonical inside `verifiedmark` prevents fragmentation across tools in the same ecosystem.
2. **Implementing Toolchains (external repositories):** Concrete verifiers, compilers, analyzers, and CLIs (such as **Terrane**, **Floorplan**, and **Plimsoll**) that implement `verifiedmark-core/0.2` plus a canonical profile and document only their own tool-specific internals (CLI flags, diagnostic IDs, proof caches, AOT backends, MCP servers).

---

## 1. Profile Identity & Discovery

Every VerifiedMark Profile **MUST** publish a Profile specification declaring:

| Field | Format | Example (WebAssembly) | Example (.NET / C#) |
| :--- | :--- | :--- | :--- |
| **Profile ID** | `verifiedmark-<ecosystem>/<major>.<minor>` | `verifiedmark-wasm/0.2` | `verifiedmark-dotnet/0.2` |
| **Core Baseline** | `verifiedmark-core/<version>` + Level | `verifiedmark-core/0.2` (Level 2) | `verifiedmark-core/0.2` (Level 2) |
| **Spec File Suffix** | `*.v.md` (Core) / `*.<ext>.v.md` (Profile) | `*.wasm.v.md` / `*.trn.v.md` | `*.cs.v.md` |
| **Manifest File** *(optional)* | `_<name>.<ext>.v.md` | `_plate.trn.v.md` | *(optional directory policy)* |
| **Implementation Artifact** | Glob / convention | `.trn/<name>.trn` | `<Name>.g.cs` |

Using the `*.v.md` / `*.<ext>.v.md` suffix convention ensures:
1. GitHub, editors, and documentation pipelines automatically render every specification as standard Markdown.
2. Universal globs (`**/*.v.md`) match every VerifiedMark specification across an entire repository without ever colliding with prose Markdown files (`README.md`, `CHANGELOG.md`, `AGENTS.md`).
3. Multiple VerifiedMark profiles can coexist inside the same polyglot repository without filename collisions, and linters can auto-detect the active profile from the suffix.

---

## 2. Permitted Extension Points

A Profile **MAY** extend `verifiedmark-core/0.2` at the following five well-defined points:

### 2.1 Host & Profile Types
A Profile may add host-native primitive, collection, or qualified types to Section 5.1 of `SPEC.md`:
- *Terrane example:* `buf` (indexed linear-memory `i64` buffer) and cross-plate qualified types `ns::TypeName` (e.g., `html::HtmlBuilder`).
- *Floorplan example:* `long` (`Int64`), `decimal` (verified via exact Z3 `Real` arithmetic), and C# `readonly record struct` snapshots.

### 2.2 Capability Tokens & Host Confinement
A Profile may register additional capability tokens under `## Permissions` (Section 4.2) and define how capabilities are enforced at compile time or runtime:
- *Terrane example:* `smt` and `wasm` nested-execution capabilities; Wasmtime import stripping so forbidden host functions cannot even be linked.
- *Floorplan example:* Roslyn analyzers (`[FloorplanCore]`, `[FloorplanCapability]`, `[FloorplanShell]`) forbidding ambient I/O APIs across both hand-written and generated (`*.g.cs`) code.

### 2.3 Profile Sections & Directives
A Profile may define additional `H2` sections or extra directives within `## Limits`:
- *Terrane example:*
  - `## Limits` additions: `- Profile: embedded | standard | heavy`, `- Wasm size: <= N KB`, `- Memory: <= N KB`, `- Fuel: <= N`, `- Overflow: bv64`.
  - Additional `H2` sections: `## Dependencies` (`#blake3` Merkle hash pins + `allow:` capability attenuation), `## Includes` (meta-plate composition), `## Entrypoint`, and `## Routes` (`METHOD /path -> handler`).
- *Floorplan example:*
  - Roslyn analyzer diagnostic mapping, SHA-256 disk proof cache (`.floorplan-cache/`), and C# `readonly record struct` positional table syntax.

### 2.4 Implementation Binding & PR Diff Hygiene
A Profile defines how Specification Documents locate their Implementation Artifacts and how PR reviews stay focused on specifications:
- Profiles **SHOULD** recommend `.gitattributes` `linguist-generated=true` rules for agent-authored or generated implementation files (e.g., `**/.trn/**/*.trn linguist-generated=true`, `*.g.cs linguist-generated=true`) so human code review centers on the VerifiedMark specification.
- Analyzers and verifiers **MUST** inspect generated/agent-owned implementation files at full strictness—marking a file `linguist-generated` for PR display **MUST NOT** exempt it from capability or contract verification.

### 2.5 Interop & Artifact Export
A Profile may define deterministic downstream exports derived from the VerifiedMark AST:
- *Terrane example:* WebAssembly Interface Types (`.wit` with `///` doc comments), static API docs (`terrane doc`), and Cranelift AOT binaries (`.cwasm`).
- *Floorplan example:* Incremental Roslyn source generation (`*.g.cs` contracts/scaffolding) and MSBuild compile-time verification diagnostics.

---

## 3. Non-Negotiable Core Invariants

No Profile **MAY** violate the following trustworthiness guarantees from `verifiedmark-core/0.2`:

1. **GFM Renderability:** Profile syntax **MUST** remain valid GitHub Flavored Markdown that renders cleanly without custom viewer plugins.
2. **Anti-Cheat Contract Overlay:** Implementation code **MUST NOT** be able to pass verification by weakening postconditions or silently adding stricter preconditions than the VerifiedMark spec declares.
3. **Monotonic Ceilings:** Whenever a Profile supports manifests or hierarchical policies, child policies and leaf specs **MUST NOT** widen parent `## Permissions` or numeric `## Limits`.
4. **No `result` Parameter Shadowing:** Functions **MUST NOT** accept a parameter named `result`.
5. **Fail-Closed Parsing:** Unclosed code fences, malformed Core contracts, unknown `## Invariants` types, or unsafe `@file(...)` paths (`..` or absolute paths) **MUST** fail verification explicitly—never silently skip checks.
6. **Deterministic Verdicts & Witnesses:** Verification results **MUST** be deterministic across runs and operating systems, emitting structured diagnostics and concrete counterexample witnesses on refutation.

---

## 4. Canonical Profiles & Known Implementations

### Canonical Language / Runtime Profiles (`profiles/`)

| Ecosystem | Profile ID | Spec Suffix | Canonical Profile Spec |
| :--- | :--- | :--- | :--- |
| **WebAssembly** | `verifiedmark-wasm/0.2` | `*.wasm.v.md` / `*.trn.v.md` | [`profiles/wasm.md`](./profiles/wasm.md) |
| **.NET / C#** | `verifiedmark-dotnet/0.2` | `*.cs.v.md` | [`profiles/dotnet.md`](./profiles/dotnet.md) |
| **Rust** | `verifiedmark-rust/0.2` | `*.rs.v.md` | [`profiles/rust.md`](./profiles/rust.md) |

### Implementing Toolchains

| Project | Implements | Tool Conformance & Bindings |
| :--- | :--- | :--- |
| **[Terrane](https://github.com/bradwestness/terrane)** | `verifiedmark-core/0.2` (Level 2) + `verifiedmark-wasm/0.2` | [Terrane Bindings](https://github.com/bradwestness/terrane/blob/main/docs/Spec-Format-Specification.md) |
| **[Floorplan](https://github.com/bradwestness/Floorplan)** | `verifiedmark-core/0.2` (Level 2) + `verifiedmark-dotnet/0.2` | [Floorplan Bindings](https://github.com/bradwestness/Floorplan/blob/main/docs/Spec-Format.md) |
| **[Plimsoll](https://github.com/bradwestness/plimsoll)** | `verifiedmark-core/0.2` (Level 2) + `verifiedmark-rust/0.2` | [Plimsoll](https://plimsoll.westness.cc) |

To propose a new canonical ecosystem Profile (such as `profiles/typescript.md` for `*.ts.v.md`, `profiles/python.md` for `*.py.v.md`, or `profiles/go.md` for `*.go.v.md`) or register a new implementing toolchain, open a Pull Request against this repository following [`VERSIONING.md`](./VERSIONING.md).
