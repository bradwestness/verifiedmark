# VerifiedMark WebAssembly Profile (`verifiedmark-wasm/0.4`)

**Status:** Working Draft `v0.4` (Canonical Runtime Profile)  
**Profile ID:** `verifiedmark-wasm/0.4`  
**Core Baseline:** `verifiedmark-core/0.4` ([`SPEC.md`](../SPEC.md))  
**Extension Rules:** [Profile & Extension Guide](../EXTENSIONS.md)

The **WebAssembly Profile** (`verifiedmark-wasm/0.4`) defines standard, tool-agnostic VerifiedMark extensions for WebAssembly 1.0/2.0, WebAssembly Component Model (`.wit`), deterministic linear-memory sandboxes, and content-addressed package composition.

Implementing toolchains (such as [Terrane](https://github.com/bradwestness/terrane)) bind this profile to their concrete spec suffix (e.g., `*.trn.v.md` or `*.wasm.v.md`), compiler pipeline, and host runtime.

---

## 1. File Conventions & Confinement

| Property | Normative Specification |
| :--- | :--- |
| **Recommended File Suffix** | `*.wasm.v.md` (or language-specific `*.<ext>.v.md` such as `*.trn.v.md`) |
| **Manifest Convention** | Directory manifest (`_plate.<ext>.v.md` or `_manifest.<ext>.v.md`) |
| **Import Confinement** | Disallowed host capabilities outside `## Permissions` (including Core `proc` subprocess host imports, `fs`, `io`, `http`, `net`, `db`, `clock`, `rng`) MUST NOT be linked into the emitted `.wasm` import table. |

All non-negotiable invariants from [`EXTENSIONS.md`](../EXTENSIONS.md) apply strictly.

---

## 2. Extended Types

Extends [Core portable types](../SPEC.md#51-core-portable-types) with:

| Type | Semantics |
| :--- | :--- |
| `buf` | Indexed linear-memory `i64` buffer with bounds-checked `len(b)` and `load(b, i)`. (For `bytes`/`string`, `len(s)` denotes **raw byte length**; see Core §6.3 for portable string predicates and SMT-LIB2 length/alphabet soundness.) |
| `<ns>::<TypeName>` | Cross-package qualified struct or enum type imported from a declared dependency (e.g., `html::HtmlBuilder`, `std/alloc/str_buf::StrBuf`). Downstream modules automatically inherit the dependency's `## Invariants` for `<ns>::<TypeName>`. |

---

## 3. Resource Ceilings (`## Limits`)

Extends Core `## Limits` (`Overflow: checked | unbounded | bv`; see Core §7.1) with WebAssembly binary size, linear-memory arena, instruction fuel, and named presets:

```markdown
## Limits
- Profile: `standard`
- Wasm size: <= 16 KB
- Memory: <= 64 KB
- Fuel: <= 100,000
- Overflow: `checked`
```

| Directive | Accepted Values |
| :--- | :--- |
| `- Profile:` | `embedded`, `standard`, `heavy` |
| `- Wasm size:` | `<= <N> [B \| KB \| KiB \| MB \| MiB]` |
| `- Memory:` | `<= <N> [B \| KB \| KiB \| MB \| MiB]` |
| `- Fuel:` | `<= <N>` (commas/underscores permitted) |

### 3.1 Named Resource Profiles

| Profile | Wasm Size | Memory (Arena) | Fuel | Overflow |
| :--- | ---: | ---: | ---: | :--- |
| `embedded` | `4 KB` | `4 KB` | `10,000` | `checked` |
| `standard` | `64 KB` | `1 MB` | `1,000,000` | `checked` |
| `heavy` | `128 KB` | `16 MB` | `50,000,000` | `checked` |

Explicit limits override the named profile for that dimension. Numeric ceilings obey **Monotonic Narrowing** (Core §1).

### 3.2 Invocation-Scoped Fuel Metering

A declared `- Fuel: <= <N>` ceiling **MUST** meter export invocation execution only, starting after module or component instantiation succeeds and resetting before each exported invocation. This keeps fuel verdicts deterministic across host OS page sizes (for example, 4 KiB vs. 16 KiB hosts where runtime `memory.init` data-segment setup behaves differently).

Instantiation and initialization **MUST** still run under a finite host allowance. Exhausting the instantiation allowance **MUST** report a `budget` or `tool` diagnostic, **MUST NOT** contribute to an invocation's reported fuel, and **MUST NOT** satisfy a scenario `fails with` assertion.

*(Non-normative note on source-shape complexity limits: metrics tied to a specific source language's syntax—such as Terrane's `Max fn params`, `Max fn branches`, `Max loop depth`, `Max fn lines`, and `Max file lines`—are tool-level policies rather than portable `verifiedmark-wasm` profile directives, since independent WebAssembly compilers do not share source-level line or branch units.)*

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

## 5. WebAssembly Interface Types (`.wit`), Federation ABI & Modeled Faults (Extension Point 2.5)

- **Canonical Federation Artifact ABI (`evidence[].artifact.abi`):** Import-free WebAssembly 1.0 modules exposing portable Core scalar exports (`bool`, `i32`, `i64`, `unit`) use the canonical ABI identifier `wasm-core-v1`.
- **Modeled Scenario Faults (`fails with "<fault>"`):** WebAssembly traps during a scenario invocation map to canonical fault names `unreachable`, `div_by_zero`, `integer_overflow`, `out_of_bounds`, `stack_overflow`, `null_call`, and `bad_signature` (preserving post-trap virtual host state for subsequent `- Then` checks and `- When` steps). Fuel/budget exhaustion, violated preconditions, and host infrastructure failures **MUST NOT** satisfy `fails with`.
- **`.wit` World Export:** Conforming verifiers SHOULD support deterministic `.wit` world export from the parsed VerifiedMark AST:
  - Module path `a/b/c` -> `package a:b-c@0.1.0;`
  - Module/function docstrings and `- Param` bullets -> `///` WIT doc comments.
  - Type mapping: `i32` -> `s32`, `i64`/`int` -> `s64`, `f64` -> `f64`, `bool` -> `bool`, `bytes` -> `list<u8>`, `buf` -> `list<s64>`, `ns::TypeName` -> kebab-case WIT identifiers.
