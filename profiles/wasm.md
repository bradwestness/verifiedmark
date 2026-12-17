# VerifiedMark WebAssembly Profile (`verifiedmark-wasm/0.2`)

**Status:** Working Draft `v0.2` (Canonical Runtime Profile)  
**Profile ID:** `verifiedmark-wasm/0.2`  
**Core Baseline:** [VerifiedMark Core `v0.2` (Level 2)](../SPEC.md)  
**Extension Rules:** [Profile & Extension Guide](../EXTENSIONS.md)

The **WebAssembly Profile** (`verifiedmark-wasm/0.2`) defines standard, tool-agnostic VerifiedMark extensions for WebAssembly 1.0/2.0, WebAssembly Component Model (`.wit`), deterministic linear-memory sandboxes, and content-addressed package composition.

Implementing toolchains (such as [Terrane](https://github.com/bradwestness/terrane)) bind this profile to their concrete spec suffix (e.g., `*.trn.v.md` or `*.wasm.v.md`), compiler pipeline, and host runtime.

---

## 1. Profile Identity & Discovery

| Property | Normative Specification |
| :--- | :--- |
| **Profile ID** | `verifiedmark-wasm/0.2` |
| **Core Baseline** | `verifiedmark-core/0.2` (Level 2) |
| **Recommended File Suffix** | `*.wasm.v.md` (or language-specific `*.<ext>.v.md` such as `*.trn.v.md`) |
| **Manifest Convention** | Directory manifest (`_plate.<ext>.v.md` or `_manifest.<ext>.v.md`) with monotonic permission and limit ceilings |
| **Import Confinement** | Disallowed host capabilities outside `## Permissions` MUST NOT be linked into the emitted `.wasm` import table. |

All non-negotiable invariants from [`EXTENSIONS.md`](../EXTENSIONS.md) apply strictly.

---

## 2. Extended Types (Extension Point 2.1)

In addition to Core portable types (`bool`, `i32`, `int`/`i64`, `float`/`f64`, `bytes`/`text`/`string`/`str`, `unit`, local structs/enums), `verifiedmark-wasm/0.2` adds:

| Type | Aliases | Semantics |
| :--- | :--- | :--- |
| `buf` | `list`, `buffer` | Indexed linear-memory `i64` buffer with bounds-checked length `len(b)` and element access `load(b, i)`. (For `bytes`/`text`, `len(s)` denotes **raw byte length**; per Core §6.3, SMT-LIB2 `String` lowering MUST prove equivalence such as `is_ascii(s)` and fail closed on literals exceeding the solver alphabet.) |
| `<ns>::<TypeName>` | — | Cross-package qualified struct or enum type imported from a declared dependency (e.g., `html::HtmlBuilder`, `std/alloc/str_buf::StrBuf`). Downstream modules automatically inherit the dependency's `## Invariants` for `<ns>::<TypeName>`. |

---

## 3. Resource Ceilings & Bitvector Overflow (`## Limits`)

Extends Core `## Limits` with WebAssembly binary size, linear-memory arena, instruction fuel, named profiles, and 64-bit wrapping bitvector semantics:

```markdown
## Limits
- Profile: `standard`
- Wasm size: <= 16 KB
- Memory: <= 64 KB
- Fuel: <= 100,000
- Overflow: `checked`
```

| Directive | Aliases | Accepted Values |
| :--- | :--- | :--- |
| `- Profile:` | `Preset` | `embedded` (`strict`), `standard` (`default`), `heavy` (`compiler`) |
| `- Wasm size:` | `Wasm`, `Binary size` | `<= <N> [B \| KB \| KiB \| MB \| MiB]` |
| `- Memory:` | `Arena`, `Arena memory` | `<= <N> [B \| KB \| KiB \| MB \| MiB]` |
| `- Fuel:` | `Instructions` | `<= <N>` (commas/underscores permitted) |
| `- Overflow:` | `SMT mode`, `Arithmetic` | Adds `bv64` (`wrapping` — 64-bit two's-complement bitvectors) alongside Core `checked` and `unbounded`/`int`. |

### 3.1 Named Resource Profiles

| Profile | Wasm Size | Memory (Arena) | Fuel | Overflow |
| :--- | ---: | ---: | ---: | :--- |
| `embedded` | `4 KB` | `4 KB` | `10,000` | `checked` |
| `standard` | `64 KB` | `1 MB` | `1,000,000` | `checked` |
| `heavy` | `128 KB` | `16 MB` | `50,000,000` | `checked` |

Explicit limits override the named profile for that dimension. Numeric ceilings compose **monotonically** from ancestor manifests: descendants MAY tighten limits and MUST NOT widen them.

---

## 4. Package Composition & Routing Sections (Extension Point 2.3)

### 4.1 `## Dependencies`

Declares package dependencies with optional **BLAKE3 Merkle root pinning** and **static capability attenuation**:

```markdown
## Dependencies
- `std` (allow: `alloc`)
- `std/html` #a1b2c3d4 (allow: `alloc`)
```

```ebnf
DepBullet = "- " "`" PackagePath "`" [ " #" HexDigest ] [ " (allow: " CapList ")" ] ;
```

- **Attenuation (`allow:`):** Every transitively linked function from that dependency MUST remain within the specified capability subset, which MUST itself be a subset of the consumer's effective `## Permissions`.
- **Hash Pinning (`#<hex>`):** Lowercase hex prefix (`>= 8` hex digits or full 64-digit BLAKE3 Merkle digest). Verification MUST fail on mismatch.
- **Closed-World Topology:** When `## Topology` is present, its `flowchart` edges MUST match `## Dependencies` exactly and remain acyclic.

### 4.2 `## Includes` (Manifests Only)

Bundles child sub-packages inside a meta-package manifest:

```markdown
## Includes
- `std/core`
- `std/alloc`
- `std/html`
```

Cyclic `## Includes` or `## Dependencies` graphs MUST be rejected.

### 4.3 `## Entrypoint`

Declares the startup export for runnable WebAssembly applications:

```markdown
## Entrypoint
- `main`
```

### 4.4 `## Routes`

Declares static HTTP routes bound to exported `## Behavior` handlers:

```markdown
## Routes
- `GET /` -> `handle_index`
- `POST /items/:id` -> `handle_update`
- `GET /static/*` -> `handle_static`
```

- Supported HTTP methods: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS`.
- Paths MUST start with `/` and contain no whitespace. `:param` segments bind route parameters; handler parameters named `headers`, `body`, `query`, `path`, or `method` (`bytes`) bind the corresponding request fields.
- Every handler MUST exist under `## Behavior` and return a validated HTTP response envelope (`bytes`). Normalized route collisions MUST fail verification.
- Inside `#### Scenario:` blocks for HTTP handlers returning a standard response envelope (`[status: u16_le][ct_len: u16_le][body_len: u32_le]...`), verifiers SHOULD support `- Then \`status == <int>\`` as a shorthand assertion on the decoded HTTP status code.

---

## 5. WebAssembly Interface Types (`.wit`) Mapping (Extension Point 2.5)

Conforming verifiers SHOULD support deterministic `.wit` world export from the parsed VerifiedMark AST:
- Module path `a/b/c` -> `package a:b-c@0.1.0;`
- Module/function docstrings and `- Param` bullets -> `///` WIT doc comments.
- Type mapping: `i32` -> `s32`, `i64`/`int` -> `s64`, `f64`/`float` -> `f64`, `bool` -> `bool`, `bytes` -> `list<u8>`, `buf` -> `list<s64>`, `ns::TypeName` -> kebab-case WIT identifiers.

---

## 6. Known Implementations

- **[Terrane](https://github.com/bradwestness/terrane)** (`*.trn.v.md`) — Self-hosted WebAssembly & Cranelift AOT language implementing `verifiedmark-core/0.2` (Level 2) + `verifiedmark-wasm/0.2`. See [Terrane Conformance & Bindings](https://github.com/bradwestness/terrane/blob/main/docs/Spec-Format-Specification.md).
