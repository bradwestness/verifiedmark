# VerifiedMark Profile & Extension Guide (`v0.4`)

**Status:** Working Draft `v0.4`  
**Core Reference:** [`SPEC.md`](./SPEC.md) (`verifiedmark-core/0.4`)  
**Versioning Policy:** [`VERSIONING.md`](./VERSIONING.md)

VerifiedMark uses a clean two-layer extension architecture:

1. **Canonical Language & Runtime Profiles (`profiles/` in this repository):** Tool-agnostic extensions defining portable spec types, semantics, and sections for an entire ecosystem (for example, `verifiedmark-wasm/0.4` for WebAssembly, `verifiedmark-dotnet/0.4` for .NET / C#, `verifiedmark-rust/0.4` for Rust, `verifiedmark-python/0.3` for Python, `verifiedmark-go/0.3` for Go, and `verifiedmark-ts/0.3` for TypeScript). Keeping language profiles canonical inside `verifiedmark` prevents fragmentation across tools in the same ecosystem.
2. **Implementing Toolchains (external repositories):** Concrete verifiers, compilers, analyzers, and CLIs that target `verifiedmark-core/0.4` (or earlier frozen Core baselines). Each tool documents its CLI flags, diagnostics, and implementation details. Tool repositories can also host draft profiles for upstream review.

---

## 1. Profile Identity & Discovery

Every VerifiedMark Profile **MUST** publish a Profile specification declaring:

| Field | Format | Example (WebAssembly) | Example (.NET / C#) |
| :--- | :--- | :--- | :--- |
| **Profile ID** | `verifiedmark-<ecosystem>/<major>.<minor>` | `verifiedmark-wasm/0.4` | `verifiedmark-dotnet/0.4` |
| **Core Baseline** | `verifiedmark-core/<version>` | `verifiedmark-core/0.4` | `verifiedmark-core/0.4` |
| **Spec File Suffix** | `*.v.md` (Core) / `*.<ext>.v.md` (Profile) | `*.wasm.v.md` / `*.trn.v.md` | `*.cs.v.md` |
| **Manifest File** *(optional)* | `_<name>.<ext>.v.md` | `_plate.trn.v.md` | *(optional directory policy)* |
| **Implementation Artifact** | Glob / convention | `.trn/<name>.trn` | `<Name>.g.cs` |

Using the `*.v.md` / `*.<ext>.v.md` suffix convention ensures:
1. GitHub, editors, and documentation pipelines automatically render every specification as standard Markdown.
2. Universal globs (`**/*.v.md`) match every VerifiedMark specification across an entire repository without ever colliding with prose Markdown files (`README.md`, `CHANGELOG.md`, `AGENTS.md`).
3. Multiple VerifiedMark profiles can coexist inside the same polyglot repository without filename collisions, and linters can auto-detect the active profile from the suffix.

---

## 2. Permitted Extension Points

A Profile **MAY** extend `verifiedmark-core/0.4` (or an earlier frozen Core baseline) at five well-defined points (see [`profiles/`](./profiles/) for concrete ecosystem definitions):

1. **Host & Profile Types:** Add host-native primitive, collection, or qualified types to Core §5.1 (for example, `decimal`, `Option<T>`, `buf`, or `ns::TypeName`).
2. **Capability Tokens & Host Confinement:** Register additional tokens under `## Permissions` (Core §4.2) and define compile-time or runtime enforcement (for example, Wasm import stripping or Roslyn `[FloorplanSpec]` / `[FloorplanCapability]` analyzers).
3. **Profile Sections & Directives:** Add profile-scoped `H2` sections (such as `## Dependencies` or `## Routes`), extra `## Limits` directives (such as `Wasm size`, `Fuel`, or `Panic`), or scenario/simulation extensions.
4. **Implementation Binding & PR Diff Hygiene:** Define how specs map to implementation artifacts. Profiles **SHOULD** recommend `.gitattributes` `linguist-generated=true` rules for generated/agent-owned implementations (for example, `*.g.cs`, `**/.trn/**/*.trn`), and verifiers **MUST** inspect them at full strictness regardless of Linguist hints.
5. **Interop & Artifact Export:** Define deterministic downstream exports derived from the AST (for example, `.wit` worlds, generated `*.g.cs` contracts, or native test suites).

---

## 3. Non-Negotiable Core Invariants

No Profile **MAY** violate these Core guarantees:

1. **GFM Renderability** (Core §2.3): Valid GitHub Flavored Markdown without custom viewer plugins.
2. **Anti-Cheat Contract Overlay** (Core §6.1): Spec contracts are authoritative; implementations cannot weaken postconditions or strengthen preconditions.
3. **Monotonic Narrowing** (Core §1, §4.3, §6.4): Child manifests, implementations, bindings, and imports cannot widen `## Permissions` or `## Limits`.
4. **`result` Reservation & Scope** (Core §5.2, §6.1–§6.2): `result` cannot name a constant or parameter, and is out of scope in `- Given` and `- When` guards.
5. **Fail-Closed Parsing & Lowering** (Core §2.7, §6.3, §7.1): Unclosed fences, malformed contracts, unknown directives/types, and unsafe paths fail explicitly.
6. **Deterministic Verdicts & Witnesses** (Core §12, `ORACLE.md`): Bit-for-bit deterministic reports with concrete counterexample witnesses on refutation.

---

## 4. Canonical Profiles & Known Implementations

### Canonical Language / Runtime Profiles (`profiles/`)

| Ecosystem | Profile ID | Spec Suffix | Canonical Profile Spec |
| :--- | :--- | :--- | :--- |
| **WebAssembly** | `verifiedmark-wasm/0.4` | `*.wasm.v.md` / `*.trn.v.md` | [`profiles/wasm.md`](./profiles/wasm.md) |
| **.NET / C#** | `verifiedmark-dotnet/0.4` | `*.cs.v.md` | [`profiles/dotnet.md`](./profiles/dotnet.md) |
| **Rust** | `verifiedmark-rust/0.4` | `*.rs.v.md` | [`profiles/rust.md`](./profiles/rust.md) |
| **Python** | `verifiedmark-python/0.3` | `*.py.v.md` | [`profiles/python.md`](./profiles/python.md) |
| **Go** | `verifiedmark-go/0.3` | `*.go.v.md` | [`profiles/go.md`](./profiles/go.md) |
| **TypeScript** | `verifiedmark-ts/0.3` | `*.ts.v.md` / `*.js.v.md` | [`profiles/typescript.md`](./profiles/typescript.md) |

### Implementing Toolchains

| Project | Status | Tool Conformance & Bindings |
| :--- | :--- | :--- |
| **[Terrane](https://github.com/bradwestness/terrane)** | `verifiedmark-wasm/0.3` on `main` (`0.4` draft in progress) | [Terrane Bindings](https://github.com/bradwestness/terrane/blob/main/docs/Spec-Format-Specification.md) |
| **[Floorplan](https://github.com/bradwestness/Floorplan)** | `verifiedmark-dotnet/0.3` on `main` (`0.4` draft in progress) | [Floorplan Bindings](https://github.com/bradwestness/Floorplan/blob/main/docs/Spec-Format.md) |
| **[Plimsoll](https://github.com/bradwestness/plimsoll)** | `verifiedmark-rust/0.3` on `main` (`0.4` draft in progress) | [Plimsoll](https://plimsoll.westness.cc) |
| **[Antivenin](https://github.com/bradwestness/antivenin)** | `verifiedmark-python/0.2` on `main` (`0.3` draft in progress) | [Conformance](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md) |
| **[Storeypole](https://github.com/bradwestness/storeypole)** | `verifiedmark-go/0.2` on `main` (`0.3` draft in progress) | [Go profile](./profiles/go.md) · [Conformance](https://github.com/bradwestness/storeypole/blob/main/CONFORMANCE.md) |
| **[Portafilter](https://github.com/bradwestness/portafilter)** | `verifiedmark-ts/0.2` on `main` (`0.3` draft in progress) | [TypeScript profile](./profiles/typescript.md) · [Conformance](https://github.com/bradwestness/portafilter/blob/main/docs/core-conformance.md) |

To propose a new canonical ecosystem Profile or register a new implementing toolchain, open a Pull Request against this repository following [`VERSIONING.md`](./VERSIONING.md).
