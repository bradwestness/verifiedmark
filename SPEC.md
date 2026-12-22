# VerifiedMark Core Specification (`v0.5`)

**Status:** Working Draft `v0.5` (Normative Specification)  
**Identifier:** `verifiedmark-core/0.5`  
**Versioning Policy:** [`VERSIONING.md`](./VERSIONING.md)

**VerifiedMark** is an open, language- and runtime-agnostic specification for **mechanically verifiable software specifications written in Markdown**. It is designed for trustworthy Spec-Driven Development (SDD): human authors write and review concise GitHub Flavored Markdown documents declaring capabilities, contracts, invariants, state machines, and scenarios, while static analyzers, SMT theorem provers (such as Z3), and deterministic test runners prove that an implementation satisfies the specification automatically.

Runtime- and language-specific extensions (such as WebAssembly resource budgets or .NET Roslyn bindings) are defined as **Profiles** on top of this Core specification; see [`EXTENSIONS.md`](./EXTENSIONS.md).

---

## 1. Conformance & Terminology

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in RFC 2119.

- **Specification Document:** A UTF-8 Markdown file (`<name>.v.md`, or profile-qualified `<name>.<ext>.v.md`) declaring the public behavioral boundary of a module, service, or test suite.
- **Manifest Document:** An optional directory-level VerifiedMark file (such as `_plate.trn.v.md`) declaring monotonic capability and limit ceilings inherited by descendant specifications.
- **Implementation Artifact:** The target-language code checked against a Specification Document (for example, `.trn/*.trn` in Terrane or `*.g.cs` in Floorplan).
- **Verifier (Oracle):** A conforming toolchain that parses a Specification Document, enforces its rules against an Implementation Artifact, and produces a deterministic pass/fail verdict with machine-readable diagnostics.
- **Monotonic Narrowing:** Across ancestor manifests, `## Implements`, `## Bindings`, `## Imports`, and modular calls, a dependent or implementing specification **MAY** tighten `## Permissions` (fewer allowed capabilities, more denied capabilities) and `## Limits` (stricter proof or resource bounds), and **MUST NOT** widen them.

A conforming `verifiedmark-core/0.5` verifier implements Sections 2–12 (only the `coverage` and `mutation` pipeline stages in Section 12 are optional). Partial or in-progress verifiers **MUST** fail closed when encountering any Core construct they do not yet enforce.

---

## 2. Lexical Rules & Document Encoding

1. **Encoding:** Documents **MUST** be valid UTF-8. A leading UTF-8 BOM (`0xEF 0xBB 0xBF`) **MUST** be ignored if present.
2. **Line Endings:** LF (`\n`) and CRLF (`\r\n`) **MUST** be treated identically.
3. **GFM Renderability:** Every conforming document **MUST** render cleanly as GitHub Flavored Markdown (GFM) using only standard headings (`#`–`####`), unordered bullet lists (`- ...`), inline code spans (`` `...` ``), GFM pipe tables, and fenced code blocks (`` ``` ``).
4. **Canonical Heading Hierarchy:**
   - **`H1` (`# <name>`):** Exactly one top-level document heading naming the module or manifest.
   - **`H2` (`## <Section>`):** Top-level specification sections. Duplicate `H2` sections of the same kind (other than multiple `## Sequence: <label>` or `## State Machine` sections) **MUST** be rejected.
   - **`H3` (`### \`<signature>\``):** Exported functions under `## Behavior` or test cases under `## Tests`.
   - **`H4` (`#### <Subsection>`):** Per-function executable subsections (`#### Case`, `#### Scenario`, `#### Fuzz`, `#### Simulate`, `#### State Machine`, `#### Sequence`).
5. **Identifiers & Paths:**
   - Identifier: `[A-Za-z_][A-Za-z0-9_]*`
   - Module path: slash-separated segments `[A-Za-z0-9_-]+(/[A-Za-z0-9_-]+)*`
   - **Safe Relative Path:** Non-empty relative path containing no leading/trailing whitespace, ASCII control characters (`< 0x20`), drive qualifiers (`:`), or leading `/` / `\`. *Spec-local* paths (used by `@file(...)`) **MUST** also reject `..` traversal. *Workspace-confined* paths (used by `## Imports`) **MAY** contain `..`, provided they resolve inside the enclosing workspace root.
   - **String Literal Escapes:** String and byte literals accept `\n`, `\r`, `\t`, `\0`, `\"`, `\'`, `\\`, `\|`, `\xNN`, and `\uXXXX`.
6. **Docstrings:** Free-form prose directly under `# <name>` (before the first `H2`) or directly under `### \`fn(...)\`` (before the first bullet, table, or `H4`), plus `- Param \`name\`: <text>` bullets, **SHOULD** be captured into the parsed AST for documentation and interface generation.
7. **Strict Parse Errors:** Unclosed fenced code blocks, missing `# <name>` headings, malformed signatures, or unrecognized Core directives **MUST** fail parsing with 1-based line (and ideally column) diagnostics.

---

## 3. Document Structure

```ebnf
Document       = Title [ Prose ] { TopSection } ;
Title          = "# " ModulePath [ " " VersionTag ] NL ;
TopSection     = PermissionsSec
               | ConstantsSec
               | InvariantsSec
               | LimitsSec
               | ImplementsSec        (* Many-to-many interface conformance *)
               | ImportsSec           (* Cross-module / cross-profile imports *)
               | BindingsSec          (* Manifest / Composition Root *)
               | BehaviorSec
               | InterfaceSec
               | TestsSec
               | ExpectFailureSec
               | StateMachineSec
               | TopologySec
               | SequenceSec
               | ProfileSection ;     (* Defined by a VerifiedMark Profile *)
```

A specification document **MUST** contain at most one of `## Behavior`, `## Interface`, or `## Tests`:
- `## Behavior` — concrete module (implementation artifact **REQUIRED**).
- `## Interface` — abstract contract-only interface (implementation artifact **MUST NOT** exist; satisfied via `## Implements` and bound via `## Bindings`).
- `## Tests` — test suite (`is_test_spec = true`, excluded from production exports).

---

## 4. Capability Boundaries (`## Permissions`)

`## Permissions` declares the least-privilege effect boundary of a module (or monotonic ceiling of a directory manifest). Every function in the implementation—including private helpers and transitively invoked dependencies—**MUST** remain within the effective capability set.

```markdown
## Permissions
- Only: `pure`
```

### 4.1 Directives

| Directive | Semantics |
| :--- | :--- |
| `- Only: <list>` | Explicit allowlist **and** implicit denylist of all unlisted capabilities. |
| `- Allow: <list>` | Adds capabilities to the allowlist. |
| `- Deny: <list>` | Explicitly forbids capabilities (takes precedence over allow). |

A document **MUST NOT** declare duplicate `- Only:` directives, mix `- Only:` with `- Allow:`, declare an empty capability list, or use unrecognized permission directives.

### 4.2 Standard Capability Vocabulary

| Capability | Meaning |
| :--- | :--- |
| `pure` | Strictly pure computation with zero host side effects (empty capability set). |
| `alloc` | Deterministic bounded memory allocation. |
| `io` | Standard console input/output. |
| `clock` | Wall or monotonic clock access (virtualizable for deterministic testing). |
| `rng` | Seeded randomness. |
| `async` | Structured concurrency and task coordination. |
| `fs` | Path-confined filesystem access (files and directories; does **not** grant subprocess execution). |
| `proc` | Confined subprocess spawning, piped child stdio, waiting, and signaling (separate from `fs`). |
| `http` | Outbound HTTP client or HTTP server capability. |
| `db` | Confined storage / database access. |
| `net` | Address-confined network sockets. |

Profiles **MAY** register additional capability tokens (see `EXTENSIONS.md`). Unrecognized capability tokens not declared by the active Profile (including removed v0.1 aliases such as `none`, `console`, `time`, or `filesystem`) **MUST** be rejected.

### 4.3 Monotonic Inheritance

When directory manifests are active, the verifier **MUST** compose ancestor manifests outermost-first before applying the leaf specification, enforcing **Monotonic Narrowing** (Section 1). Omitting `## Permissions` on a leaf inherits the effective parent policy.

---

## 5. Types, Constants & Structural Invariants

### 5.1 Core Portable Types

Function signatures under `## Behavior`, `## Interface`, and `## Tests` **MUST** accept the following portable Core types:

| Spec Type | Canonical Meaning |
| :--- | :--- |
| `bool` | Boolean (`true` / `false`). |
| `i32` | Signed 32-bit integer. |
| `i64` | Signed 64-bit integer. |
| `int` | Host-default signed integer (`i64` in Core unless a Profile specifies otherwise, e.g., `i32` in `.NET`). |
| `f64` | IEEE 754 64-bit floating point. |
| `bytes` | Raw byte sequence. |
| `string` | Text string (encoding/length unit defined by the active Profile; UTF-8 in Core). |
| `unit` | Empty / void return value. |
| `TypeName` | Named struct, record, or enum declared in the module. |

Profiles **MAY** add host-specific types (such as `decimal`, `long`, `buf`, or qualified cross-module `ns::TypeName`).

### 5.2 `## Constants`

Declares module-wide named constants substituted into contracts, invariants, fuzz ranges/properties, inline example tables, and `#### Case` blocks:

```markdown
## Constants
- `MAX_ITEMS = 1024`
- `GREETING = "Hello!\n"`
```

**Normative Rules:**
1. **Reserved `result` Name:** No constant **MAY** be named `result`.
2. **Uniqueness:** Duplicate constant declarations in the same document **MUST** be rejected.
3. **Lexical Precedence:** Method parameters (in `## Behavior` contracts) and declared struct fields (in `## Invariants`) **MUST** take precedence over module constants so a constant can never silently shadow a parameter, struct field, or `result`.
4. **Document-Order Independence:** `## Constants` **MAY** appear anywhere at `H2` in the document (before or after `## Behavior` / `## Invariants`); verifiers **MUST** resolve constant references across contracts, invariants, and `#### Fuzz` bounds after collecting all module constants.

### 5.3 `## Invariants`

Declares structural invariants bound to named struct/record types:

```markdown
## Invariants
- `RingBuffer`: `0 <= count <= cap and cap > 0`
```

**Normative Semantics:**
1. Unqualified field names inside an invariant expression resolve to fields of the named type.
2. Every non-constant, non-enum-member identifier inside an invariant expression **MUST** resolve to a declared field of the named type; unknown or miscased field names and empty target types **MUST** fail verification (preventing vacuous proofs).
3. For **every function** in the module—exported functions, non-exported internal helpers, and downstream consumers importing the type—every input parameter of type `T` automatically assumes `T`'s invariant(s) on entry, and every return value or mutated (`mut`) parameter of type `T` automatically requires `T`'s invariant(s) to be proved on exit.
4. **Wrapped-Return Invariants:** When the active Profile supports modeling an optional or fallible wrapper containing `T` (`Option<T>` / `T?` or `Result<T, E>`), the verifier **MUST** require `T`'s invariant(s) on exit guarded by presence/success (`result is Some implies inv(unwrap(result))` / `result.HasValue implies inv(result.Value)` and `result is Ok implies inv(unwrap(result))`). Symmetrically, modular callers **MAY** assume `T`'s invariant(s) on the `Some` / non-null / `Ok` branch. Unmodeled wrapper types **MUST** fail closed.
5. **Loop & Cross-Module Preservation:** When a function mutates a local variable of type `T` inside a loop, verifiers **MUST** preserve `T`'s invariant(s) across loop iterations. When a type `T` is imported across modules or Profiles (`## Imports`), its `## Invariants` travel with `T` across the module boundary.
6. Referencing an unknown or ambiguous type name in `## Invariants` **MUST** fail verification.

---

## 6. Behavioral Contracts (`## Behavior`)

Functions declared under `## Behavior` define the module's **public API** (spec-driven visibility). Implementation functions not declared under `## Behavior` are private helpers: they are still verified for safety and capabilities, but **MUST NOT** be exported across module boundaries.

### 6.1 Function Signatures (`H3`)

```markdown
### `ClampTimeoutSeconds(requestedSeconds: int, minSeconds: int, maxSeconds: int) -> int`

Clamps a requested timeout into `[minSeconds, maxSeconds]`.

- Param `requestedSeconds`: Caller-supplied timeout in seconds.

- Given `1 <= minSeconds <= maxSeconds`
- Returns `minSeconds <= result <= maxSeconds`
- When `requestedSeconds < minSeconds`, returns `result == minSeconds`
- When `requestedSeconds > maxSeconds`, returns `result == maxSeconds`
- When `minSeconds <= requestedSeconds <= maxSeconds`, returns `result == requestedSeconds`
```

**Normative Rules:**
1. **Reserved `result` Name:** No function parameter **MAY** be named `result` (prevents variable-capture bypasses in postconditions).
2. **Exact Signature Parity:** Parameter arity, parameter types, and return type **MUST** match the implementation.
3. **Anti-Cheat Contract Overlay:** Before invoking the formal verifier, the verifier **MUST** treat the specification's `Given` preconditions and `Returns`/`When` postconditions as authoritative—overlaying them onto the implementation so an agent or author cannot pass verification by weakening postconditions or silently strengthening preconditions in implementation code.
4. **No Silent Prose (`- Unchecked: \`<reason>\``):** Every exported function under `## Behavior` **MUST** carry at least one mechanical verification obligation—a postcondition (`- Returns` or `- When ..., returns`), an executable check (inline example table with at least one row, `#### Case:`, `#### Scenario:`, `#### Fuzz`, `#### Simulate`, or participation in a `State Machine` or `Sequence`), or an explicit opt-out directive:

```markdown
- Unchecked: `FFI shim awaiting contract`
```

`- Unchecked:` **MUST** carry a non-empty backtick-delimited reason string, **MUST NOT** be duplicated on the same function, and is valid only on `## Behavior` exports (not `## Interface` or `## Tests`). A `## Behavior` export with neither an obligation nor `- Unchecked:` **MUST** be rejected at `parse` (tools migrating legacy codebases **MAY** provide an explicit ratcheting baseline that only permits the unchecked count to decrease).

### 6.2 BDD Contract Clauses

| Clause | Semantics | Logical Form |
| :--- | :--- | :--- |
| `- Given \`<expr>\`` | Precondition assumed on entry. | `requires(<expr>)` |
| `- Returns \`<expr>\`` | Unconditional postcondition proved on exit. | `ensures(<expr>)` |
| `- When \`<cond>\`, returns \`<post>\`` | Conditional postcondition. | `ensures(<cond> implies <post>)` |

**`result` Scope:** The reserved identifier `result` is strictly **out of scope** in `- Given` preconditions and in the `<cond>` guard of `- When \`<cond>\`, returns \`<post>\``; it is valid only in `- Returns` and `<post>`. This covers bare `result` and `result.<field>`, excluding `.result` member access (such as `r.result`) and string literals. Guarded postconditions over wrapped returns use `implies` (e.g., ``- Returns `result is Ok implies unwrap(result) <= subtotal` ``). Referencing `result` in a `- Given` clause or `- When` condition **MUST** be rejected.

### 6.3 Contract Expression Grammar & Precedence

From **highest** to **lowest** precedence:

| Prec. | Category | Syntax | Notes |
| :---: | :--- | :--- | :--- |
| 1 | Primary | `<int>`, `<decimal>`, `"<str>"`, `true`, `false`, `<ident>`, `(<expr>)`, `if <c> then <a> else <b>` | Plus built-in primitives below. |
| 2 | Postfix | `<expr>.<field>` | Struct/record field or enum member access (left-associative). |
| 3 | Unary | `not`, `-` | Logical negation and unary minus. |
| 4 | Multiplicative | `*`, `/`, `%` | Left-associative. |
| 5 | Additive | `+`, `-` | Left-associative. |
| 6 | Shift | `<<`, `>>` | Left-associative integer left shift and arithmetic right shift. |
| 7 | Bitwise AND | `&` | Left-associative integer bitwise AND (higher precedence than comparisons so `x & 1 == 0` parses as `(x & 1) == 0`). |
| 8 | Bitwise XOR | `^` | Left-associative integer bitwise XOR. |
| 9 | Bitwise OR | `\|` | Left-associative integer bitwise OR. |
| 10 | Ordering & Predicates | `<`, `<=`, `>`, `>=` (chainable); `<e> is [not] <Variant>`; `<e> between <lo> and <hi>` | Chained ordering comparisons (`0 <= x <= n`) desugar to `(0 <= x) and (x <= n)`. |
| 11 | Equality | `==`, `!=` (non-chaining) | Lower precedence than ordering so boolean equivalences like `is_positive(x) == x > 0` parse cleanly. |
| 12 | Conjunction | `and` | Left-associative, short-circuiting. |
| 13 | Disjunction | `or` | Left-associative, short-circuiting. |
| 14 | Implication | `implies` | Right-associative, short-circuiting. |

**Built-In Contract Primitives:**

| Primitive | Semantics |
| :--- | :--- |
| `len(x)` | Non-negative length of a byte sequence, string, or indexed collection. |
| `is_empty(s)` | `true` iff string or byte sequence `s` has zero length (`len(s) == 0`). |
| `starts_with(s, p)` | `true` iff `s` begins with exact prefix `p` (ordinal, case-sensitive). |
| `ends_with(s, p)` | `true` iff `s` ends with exact suffix `p` (ordinal, case-sensitive). |
| `contains(s, p)` | `true` iff `s` contains exact substring `p` (ordinal, case-sensitive). |
| `is_ascii(s)` | `true` iff every unit/scalar in `s` lies in `0x00..=0x7F`. |
| `is_ascii_printable(s)` | `true` iff every unit/scalar in `s` lies in printable ASCII `0x20..=0x7E`. |
| `is_ascii_alphanumeric(s)` | `true` iff every unit/scalar in `s` lies in `[A-Za-z0-9]`. |
| `has_control_chars(s)` | `true` iff `s` contains at least one ASCII control character (`0x00..=0x1F` or `0x7F`). |
| `tag(e)` | Zero-based discriminant index of an enum value. |
| `old(e)` | Pre-state value of a mutated parameter or field (valid in postconditions only). |
| `load(buf, i)` / `load_u8(bytes, i)` | Indexed element or unsigned byte (`0..=255`) access. |
| `forall(i, lo, hi, body)` | Bounded universal quantifier: `body` holds for every integer `i` with `lo <= i < hi`. |
| `exists(i, lo, hi, body)` | Bounded existential quantifier: `body` holds for at least one integer `i` with `lo <= i < hi` (dual of `forall`: `not forall(i, lo, hi, not (body))`). |
| `count(i, lo, hi, body)` | Bounded integer count (`>= 0`) of indices `i` with `lo <= i < hi` for which `body` holds (`0 <= count(...) <= max(0, hi - lo)`). |
| `permutation(a, b)` | `true` iff indexed collections `a` and `b` have equal length (`len(a) == len(b)`) and identical element multiplicities (for every value `v`, `count(i, 0, len(a), load(a, i) == v) == count(j, 0, len(b), load(b, j) == v)`). |

**String Length & Alphabet Soundness:** When lowering strings to an SMT theory whose length primitive counts Unicode scalar values (such as SMT-LIB2 2.6 `(str.len s)`), a verifier **MUST NOT** conflate solver length with a host runtime's byte length or UTF-16 code-unit length without proving equivalence (for example, discharging `is_ascii(s)`, BMP-only for UTF-16, or modeling raw code units directly), and **MUST** fail closed on string literals exceeding the solver's modeled alphabet (for example, `> U+2FFFF` in SMT-LIB2 2.6). Verifiers **MAY** omit the equivalence obligation for emptiness-only comparisons (`len(s) == 0`, `!= 0`, `> 0`, `<= 0`, `< 1`, `>= 1`), which are invariant across byte, UTF-16 code-unit, and Unicode scalar lengths. *(Non-normative note: older SMT solvers such as Z3 4.8.x can time out intersecting Kleene-star regexes; asserting the tautological hierarchy `is_ascii_alphanumeric(s) implies is_ascii_printable(s)` and `is_ascii_printable(s) implies (is_ascii(s) and not has_control_chars(s))` lets solvers discharge subset obligations by unit propagation.)*

### 6.4 Modular-Call Soundness & Anti-Circularity

When a verifier performs assume-guarantee modular verification (or inlines a callee's specification/body across verified specs):

1. **Anti-Circularity Watermark:** A callee's `Returns` / `When` postconditions **MUST NOT** be assumed while discharging earlier safety obligations (overflow, division-by-zero, bounds, panic-freedom) or the callee's own `- Given` preconditions at a call site. Otherwise a callee with an unsatisfiable `Given` and vacuously proved `Returns false` could discharge its own false precondition.
2. **Fail-Closed Recursion & Cycles:** Direct recursion, intra-module mutual recursion, and cross-module call cycles without a verified termination measure **MUST** fail closed rather than assuming unproved postconditions.
3. **Limits Monotonicity:** Cross-spec modular calls, `## Implements`, and `## Bindings` **MUST** enforce **Monotonic Narrowing** (Section 1) on `## Limits` alongside `## Permissions`.

### 6.5 Balanced `bool` Coverage & Trivial-Stub Non-Vacuity

A specification whose contracts or concrete checks can be satisfied by a trivial constant return body fails to constrain behavior:

1. **Balanced `bool` Examples:** Any `bool`-returning `## Behavior` export (not marked `- Unchecked:`) verified solely by concrete examples (`|` tables or `#### Case:` blocks, without formal postconditions, `#### Scenario:`, `#### Fuzz`, `#### Simulate`, or diagrams) **MUST** declare evidence for **both** `true` and `false` return outcomes; missing either outcome **MUST** be rejected at `parse`.
2. **Trivial-Stub Refutation (`vacuity`):** During Stage 10 (`vacuity`, Section 12), a conforming verifier **MUST** test each non-`- Unchecked` `## Behavior` export against trivial constant stubs for its return type (`true` and `false` for `bool`, `0` for integer types, `""` for `string`/`bytes`). If any trivial stub still satisfies all declared contracts and concrete checks for that export, verification **MUST** fail at `stage: "vacuity"` with a `witness` of `kind: "vacuity"` identifying the surviving stub (unless covered by an explicit ratcheting migration baseline). For `bool` exports, rejecting both `true` and `false` stubs mechanically enforces balanced `true`/`false` coverage across formal contracts as well as examples.

---

## 7. Verification Limits (`## Limits`)

`## Limits` configures formal arithmetic proof rules (and, via Profiles, runtime resource ceilings).

```markdown
## Limits
- Overflow: checked
```

### 7.1 Core Arithmetic Proof Mode (`Overflow`)

| Value | Semantics |
| :--- | :--- |
| `checked` | Proves that integer arithmetic never overflows or underflows its declared bit width and that divisors are never zero (including `MinValue / -1` and `MinValue % -1` for signed integers). |
| `unbounded` | Verifies contracts over mathematical unbounded integers. |
| `bv` | Models each integer operand as an exact two's-complement bit-vector matching its declared bit width (supporting bitwise/shift operators; division/remainder by zero remains forbidden). |

Profiles **MAY** define additional numeric or semantic directives (such as binary size, memory, fuel, or panic-freedom), which **MUST** obey **Monotonic Narrowing** (Section 1).

When `- Overflow:` is omitted, Core defaults to `unbounded` unless the active Profile specifies otherwise (for example, `checked` in the Rust Profile). Unknown, empty, or duplicate `- Overflow:` directives **MUST** be rejected at parse time so typos can never silently degrade overflow checking to `unbounded`.

---

## 8. Concrete Examples, Fuzzing & Simulation

### 8.1 Inline GFM Example Tables

A GFM pipe table directly beneath `### \`fn(...)\`` defines concrete acceptance tests executed against the verified artifact:

```markdown
| requestedSeconds | minSeconds | maxSeconds | returns |
| --- | --- | --- | --- |
| 0 | 1 | 120 | 1 |
| 500 | 1 | 120 | 120 |
```

- Headers **MUST** name the function parameters plus `returns` (for non-`unit` functions), and **MAY** include `seed` (deterministic RNG/clock seed), `stdin` (UTF-8 or raw bytes seeding the virtual standard input buffer before invocation; defaults to `""` when omitted), `stdout` (exact captured UTF-8 standard output), and `stderr` (exact captured UTF-8 standard error; not asserted when omitted).
- **Typed Cell Values:**
  - Integers: decimal or `0x`/`-0x` hex (optional `_` / `,` separators).
  - Decimals / floats: standard decimal notation (`19.99`, `-0.5`).
  - Booleans: `true`, `false`.
  - Strings / bytes: `"..."` (UTF-8), `'...'` (single-quoted UTF-8 where `"` requires no escaping, ideal for inline JSON/HTML), or `b"..."` (raw bytes) using Section 2 string literal escapes.
  - Lists / buffers: `[v1, v2, ...]`.
  - Enums: `Variant` or `Variant(arg1, ...)`.
  - Structs / records: `Type { field: val, ... }`, `{ field: val, ... }`, or positional `Type(arg1, ...)`.
  - Unit: `unit`.

*Note:* A function's `Given` clauses define its proof domain. Example rows
exercise their stated inputs and check their stated outputs, including rows
whose inputs are outside that domain. Those rows leave the proof domain
unchanged.

### 8.2 Multi-Line `#### Case: <label>` & `@file(...)` Fixtures

````markdown
#### Case: escaped HTML payload
- `input`:
```text
<script>alert("x")</script>
```
- `stdin`: `"Ada\n"`
- `returns`: `@file("fixtures/escaped.html")`
- `stderr`: `""`
````

- **Optional Virtual Stdio Bindings:** `#### Case` **MAY** declare `- \`stdin\`:` (seeding virtual `stdin` before invocation), `- \`stdout\`:`, and `- \`stderr\`:` (including fenced code blocks and `@file(...)` fixtures).
- **Struct-Field Return Assertions:** Instead of matching an entire returned record with `- \`returns\`:`, a `#### Case` **MAY** declare one or more dotted field assertions (`- \`returns.<field>\`: <val>` or nested `- \`returns.<f1>.<f2>\`: <val>`). Mixing bare `returns` with `returns.<field>` in the same `#### Case` **MUST** be rejected at `parse`.
- **Post-Call Mutated-Parameter Assertions:** For functions with mutable parameters, a `#### Case` **MAY** assert post-call parameter state via `- \`after <param>\`: <val>` or `- \`after <param>.<field>\`: <val>`. `<param>` **MUST** name a declared parameter of the function; referencing an unknown parameter or malformed field path **MUST** be rejected at `parse`.

`@file("<rel-path>")` loads raw bytes relative to the specification directory. Every `@file(...)` occurrence (including inside backtick-wrapped table cells and lines with multiple references) **MUST** satisfy the **spec-local Safe Relative Path** rule in Section 2.

### 8.3 Stateful Host Scenarios (`#### Scenario: <label>`)

For functions with host capabilities (`db`, `fs`, `proc`, `http`, `io`, `rng`, `clock`), `#### Scenario: <label>` declares deterministic pre-state setup, invocation arguments, and post-state assertions executed against virtualized host engines (zero mock glue code):

```markdown
#### Scenario: paying an unpaid order persists paid=true and rejects double-pay
- Given `db["order:ord1"] = '{"id":"ord1","cents":2500,"paid":false}'`
- Given `http POST "https://pay.test/charge" -> 200 '{"ok":true}'`
- Given `fs["config/currency.txt"] = "USD"`
- When `pay_order("ord1")`
- Then `returns contains '"paid":true'`
- Then `db["order:ord1"] == '{"id":"ord1","cents":2500,"paid":true}'`
- Then `http POST "https://pay.test/charge" was called`
- When `pay_order("ord1")`
- Then `returns contains "already paid"`
```

Normative Core scenario clauses:
- **Setup (`- Given ...`):**
  - `db["<key>"] = <bytes>` — seeds virtual KV/database key before execution.
  - `db["<key>"] is absent` — explicitly asserts the key begins absent.
  - `fs["<path>"] = <bytes>` — seeds virtual filesystem path before execution.
  - `fs["<path>"] is absent` — explicitly asserts the filesystem path begins absent.
  - `fs dir "<path>" exists` — seeds an empty virtual directory at a spec-local Safe Relative Path before execution.
  - `stdin = <bytes>` — seeds the virtual `stdin` buffer before execution (may be re-seeded between sequential `- When` steps).
  - `proc "<cmd>" ["<arg1>", ...] -> exit <int> [stdout <bytes>] [stderr <bytes>]` — registers a deterministic virtual subprocess transcript (the `[args]` list, `stdout`, and `stderr` clauses are optional; exit code **MUST** be an integer).
  - `proc "<cmd>" ["<arg1>", ...] -> not_found` / `-> timeout` — registers a deterministic virtual subprocess launch or timeout failure.
  - `http <METHOD> "<url>" -> <status> <bytes>` — registers a deterministic virtual HTTP response.
  - `http <METHOD> "<url>" -> timeout` — registers a deterministic virtual HTTP timeout failure.
  - `http request <METHOD> "<target>" [headers {"K": "V", ...}] [body <bytes>]` — seeds an inbound virtual HTTP server request context for server-side handler/middleware scenarios.
  - `clock = "<rfc3339-utc>"` — sets the deterministic starting virtual UTC timestamp (e.g., `clock = "2026-01-01T00:00:00Z"`).
  - `seed = <int>` — optional deterministic RNG/clock seed.
- **Invocation (`- When ...`):**
  - `When \`<fn>(arg1, ...)\`` — invokes an exported function of the module (validating callee existence and arity). A scenario **MAY** contain multiple `- When ...` / `- Then ...` steps and **MAY** include additional `- Given ...` bullets between sequential `- When` steps to re-stub virtual host fixtures (such as changing an HTTP response from `503` to `200` for a retry step); all steps within a single `#### Scenario:` execute sequentially against the same persistent virtual host state (`db`, `fs`, `http` request log, and seeded RNG/clock).
  - `When \`advance_clock(<duration>)\`` — advances the virtual host clock by a non-negative duration literal using unit `ms`, `s`, `m`, or `h` (e.g., `500ms`, `30s`, `5m`, `1h`) between sequential `When` steps.
- **Post-state assertions (`- Then ...`):**
  - `returns == <val>` — exact typed return equality for the most recent `When` call.
  - `returns contains <bytes>` — byte-slice containment check on `bytes`/`text` returns.
  - `stdout == <bytes>` — exact captured UTF-8 stdout equality for the most recent `When` call.
  - `stdout contains <bytes>` — byte-slice / UTF-8 substring containment check on captured stdout for the most recent `When` call.
  - `stderr == <bytes>` — exact captured UTF-8 stderr equality for the most recent `When` call.
  - `stderr contains <bytes>` — byte-slice / UTF-8 substring containment check on captured stderr for the most recent `When` call.
  - `db["<key>"] == <bytes>` / `db["<key>"] is absent` — post-invocation KV/database state.
  - `fs["<path>"] == <bytes>` / `fs["<path>"] is absent` — post-invocation filesystem state.
  - `fs dir "<path>" exists` / `fs dir "<path>" is absent` / `fs dir "<path>" contains "<name>"` — post-invocation virtual directory state (`<path>` **MUST** be a spec-local Safe Relative Path).
  - `proc "<cmd>" was called` / `was not called` / `was called with ["<arg1>", ...]` — asserts virtual subprocess invocations.
  - `proc "<cmd>" was called <N> times` / `was called <N> times in last call` — asserts exact non-negative integer count (`N >= 0`) of matching virtual subprocess invocations (negative or non-integer `N` **MUST** be rejected at `parse`).
  - `http response status == <int>` — asserts the inbound HTTP server response status code (`100 <= status <= 599`; out-of-range or non-integer status **MUST** be rejected at `parse`).
  - `http response header "<name>" == <bytes>` / `http response header "<name>" contains <bytes>` — asserts a response header value (`<name>` **MUST** be non-empty).
  - `http response body == <bytes>` / `http response body contains <bytes>` — asserts the HTTP response body.
  - `http <METHOD> "<url>" was called` — asserts at least one matching outbound virtual HTTP request was dispatched.
  - `http <METHOD> "<url>" was called with <bytes>` — asserts a matching outbound virtual HTTP request was dispatched with exact request body `<bytes>`.
  - `http <METHOD> "<url>" was called <N> times` — asserts exact count (`N >= 0`) of matching outbound virtual HTTP requests dispatched across the scenario so far (counting every dispatched attempt, including attempts that received a fixture timeout).
  - `http <METHOD> "<url>" was called <N> times in last call` — asserts exact count (`N >= 0`) of matching outbound virtual HTTP requests dispatched by the most recent function invocation (`advance_clock` leaves the latest invocation unchanged; fails if no function invocation has run yet).
  - `http <METHOD> "<url>" was not called` — asserts no matching outbound virtual HTTP request was dispatched.
  - `fails with "<fault>"` — asserts that the most recent function invocation ended with the named modeled failure `<fault>` (settling the invocation so subsequent `- Then` clauses can inspect the resulting virtual host state and later `- When` steps can continue). Profiles map supported runtime exceptions or traps to stable fault names and define which modeled failures permit continuation; ordinary returned error values remain typed returns when modeled that way. Infrastructure errors, unresolved effects, budget exhaustion, violated preconditions, and inconclusive proofs **MUST NOT** satisfy `fails with`.

Both double-quoted (`"..."`) and single-quoted (`'...'`) UTF-8 string literals are accepted inside `#### Scenario:` clauses, using Section 2 string literal escapes. Profiles **MAY** add domain-specific `When`, `Then`, or fault-injection directives (such as `Then status == <int>` for HTTP response envelopes or simulator-specific crash/fault clauses). Each `#### Scenario:` block **MUST** begin from a fresh, isolated virtual host state.

### 8.4 Deterministic Fuzz Properties (`#### Fuzz`)

```markdown
#### Fuzz (25 runs, `s`: bytes(0..=32), `k`: int(1..=25))
- `decrypt(encrypt(s, k), k) == s`
```

- Executes exactly `N` deterministic seeded runs (`1 <= N <= 10,000`). Required endpoint samples count toward `N`.
- A verifier **MUST** reject a one-run block at `parse` if any standard generator declares distinct lower and upper bounds after substituting constants. A one-run block may use only singleton generator ranges.
- Cover each generator dimension's required endpoints within the declared total without taking the Cartesian product of all arguments. If the declared generators and preconditions prevent endpoint coverage, report a failed `scenario` diagnostic; a verifier **MUST NOT** add extra runs to compensate.
- Standard generators: `int(lo..=hi)`, `bytes(lo..=hi)`, `ascii(lo..=hi)`, `buf(len_lo..=len_hi, val_lo..=val_hi)`.
- Failures **MUST** report the failing seed and concrete witness inputs.

### 8.5 Multi-Seed Chaos Simulation (`#### Simulate`)

```markdown
#### Simulate (50 seeds, seed_start: 1000)
- Given `clock = "2026-01-01T00:00:00Z"`
- Given `db["order:ord1"] = '{"paid":false}'`
- `run_broker(8, 25, 40, 20) == 8`
```

- Sweeps `N` sequential seeds (`1 <= N <= 10,000`, default `seed_start = 1`, `seed_start >= 0`, and `seed_start + N - 1 <= 2^63 - 1`); malformed headers, out-of-range bounds, seed-range overflow, or `#### Simulate` blocks with zero property bullets **MUST** be rejected at parse time.
- **Optional Pre-State (`- Given ...`):** A `#### Simulate` block **MAY** declare one or more `- Given \`...\`` bullets before its bindings and property expressions using the Section 8.3 setup grammar (excluding `seed = ...`, which is controlled by the `Simulate` header and **MUST** be rejected inside `#### Simulate`). Each seed executes from a fresh virtual host initialized with those `Given` bindings.
- **Simulation-Local Result Bindings (`- \`let <ident> = <expr>\``):** A `#### Simulate` block **MAY** declare immutable local bindings after any `- Given` / profile `- Fault` directives and before its property bullets to capture a single verified invocation's result within a seed so later property bullets inspect the same call without re-invoking it. `<ident>` **MUST** be a valid identifier, **MUST NOT** be `result`, and **MUST NOT** rebind an earlier binding in the same `#### Simulate` block. All bindings and virtual host state **MUST** be cleared before starting the next seed or replaying the first seed. Two explicit function calls remain two separate invocations even when their arguments are identical.
- **Profile Fault Injection:** Engine-specific chaos and durability fault-injection directives (such as torn writes, disk-full conditions, simulated crashes, latency distributions, or network partitions) are defined by language/runtime Profiles (`EXTENSIONS.md`) rather than Core. Any probabilistic profile fault **MUST** draw exclusively from the run's seeded virtual RNG so determinism is preserved.
- **Replay Determinism Gate:** The verifier **MUST** execute the first seed twice and assert identical return value, stdout, and resource usage.
- Failures **MUST** report the failing `seed` for single-seed deterministic replay.

---

## 9. Executable Mermaid Diagrams

All diagrams use standard ```` ```mermaid ```` fences so they render natively in Markdown viewers while serving as executable verification gates.

### 9.1 Closed-World State Machines (`stateDiagram-v2`)

State machines may be declared in two canonical placements:

1. **Function-bound (`#### State Machine`):** Nested directly under a transition function `### \`step(state: S, event: E) -> R\`` in `## Behavior`, with optional directives `- Terminal check: \`<fn>\``, `- Accepted: \`<Variant>\``, and `- Rejected: \`<Variant>\``.
2. **Module-level (`## State Machine`):** At `H2` when a specification focuses on a single state machine, with an optional `- Verify: \`<fn>\`` directive binding the diagram to the transition function.

**Closed-World Verification Semantics:**
- Every diagram state and event **MUST** correspond 1-to-1 with the implementation's state/event enum definitions (no undocumented enum states or backdoor transitions).
- When `[*] --> Initial` and `Terminal --> [*]` markers are present, the verifier **SHOULD** check reachability and dead-end/livelock soundness.
- Every drawn `From --> To : Event` transition **MUST** be accepted and transition to `To`; every omitted `(State, Event)` pair **MUST** be rejected—verified either exhaustively via SMT proof or exhaustive Cartesian execution over `|State| x |Event|`.

### 9.2 Interaction Sequences (`## Sequence` / `#### Sequence`)

Uses `sequenceDiagram` with optional `- Seed: <N>`:
- **Participant Binding:** A single unbound receiver addresses the local module implicitly. When a sequence invokes functions on multiple implementation receivers, each implementation receiver **MUST** be bound explicitly using standard Mermaid `participant <Alias> as <workspace/module>` (or `actor <Alias> as <workspace/module>`) resolved against the verified workspace module graph before export lookup. Duplicate participant aliases **MUST** be rejected at `parse`, and missing or ambiguous receiver bindings **MUST** fail at `dependencies` before dispatch. External callers that never receive a verified invocation need no module binding (any `as <Label>` on an external caller is treated as a Mermaid display label rather than a module path).
- Call: `A->>B: fn(args...)`
- Optional expected return: `B-->>A: <TypedVal | _ | any>` (matches the innermost pending call in LIFO call-stack order; omitting a return arrow leaves the return value unconstrained)
- Optional stdout check: `Note ...: stdout "..."` (bound to the preceding call).

### 9.3 Closed-World Dependency Topology (`## Topology`)

Uses `flowchart LR|RL|TB|TD|BT` with capability-labeled edges (`modA -->|alloc, io| modB`). Enforces closed-world parity with declared dependencies, rejects forbidden capabilities, and rejects cycles.

---

## 10. Spec-Only Interfaces, Conformance, DI & Federation

VerifiedMark supports dependency inversion without runtime reflection or mock classes:

### 10.1 Spec-Only Interfaces & Refinement (`## Interface`)

An interface specification uses `## Interface` in place of `## Behavior` to declare a pure contract boundary with **no** implementation artifact:

```markdown
# payments/gateway

Abstract payment gateway contract for charging customer orders.

## Permissions
- Only: `alloc`

## Interface

### `charge_order(order_id: bytes, cents: int) -> bool`

Attempts to charge `cents` for `order_id`.

- Given `cents > 0`
- When `len(order_id) == 0`, returns `result == false`
```

- An interface specification **MUST NOT** be paired with an implementation artifact (presence of an implementation file for a `## Interface` spec is a verification error).
- Consumers depending on an interface MAY be verified modularly against its `## Permissions` and `## Interface` contracts alone.

**Behavioral Subtyping (Refinement) Relation:** A concrete implementation `A` **refines** an interface `I` (checked uniformly by `## Implements` and `## Bindings`) if and only if `A`:
1. stays within `I`'s `## Permissions` ceiling,
2. monotonically satisfies `I`'s `## Limits` bounds (`Overflow` and any profile-defined limits),
3. exports every function declared in `I` with exact matching signature parity, and
4. satisfies every `Given` / `When` / `Returns` contract and `## Invariants` of `I` via SMT contract overlay.

### 10.2 Many-to-Many Conformance (`## Implements`)

An implementing `## Behavior` specification **MAY** declare `## Implements` to assert that a concrete type (or the entire module) satisfies one or more `## Interface` specifications without implying compile-time single-winner DI wiring:

```markdown
## Implements
- `CappedFlatDiscount` : `discount_policy`
- `PercentDiscount` : `discount_policy`
```

For module-level specs without a named concrete type, omit the target prefix (``- `payments/gateway` ``).

- Multiple concrete types or modules **MAY** implement the same `## Interface` simultaneously within a workspace.
- `## Implements` **MUST NOT** appear on `## Interface` or `## Tests` documents.
- Every declared entry **MUST** satisfy the behavioral subtyping (refinement) relation in Section 10.1.

### 10.3 Compile-Time Bindings (`## Bindings`)

A directory manifest (such as `_plate.trn.v.md`) or composition root designates the single-winner default concrete `## Behavior` implementation for an abstract interface via `## Bindings`:

```markdown
## Bindings
- `payments/gateway` = `payments/stub_gateway`
```

**Normative Conformance Rules:**
1. The left-hand target **MUST** resolve to a `## Interface` specification and the right-hand target **MUST** resolve to a concrete `## Behavior` module (or profile-qualified type, such as `module::ConcreteType`).
2. **Single-Winner Uniqueness:** Duplicate `## Bindings` entries with the same left-hand interface target in the same manifest/document **MUST** be rejected at parse time (use `## Implements` for many-to-many conformance).
3. **Behavioral Subtyping Proof:** Before linking, the verifier **MUST** prove that the bound implementation refines the interface (Section 10.1).
4. **Fail-Closed Unbound Interfaces:** Linking or executing a concrete module that depends on an unbound `## Interface` **MUST** fail at the `dependencies` stage.

### 10.4 Multi-Language Workspace Federation (`## Imports`)

A specification in a polyglot workspace **MAY** declare `## Imports` to reference sibling specifications belonging to another VerifiedMark profile (`*.cs.v.md`, `*.rs.v.md`, `*.wasm.v.md`):

```markdown
## Imports
- `pricing` from `../rust-core/src/pricing.rs.v.md`
- `../wasm-codec/codec.wasm.v.md` (allow: `alloc`)
```

**Normative Federation Rules:**
1. **Path Safety & Workspace Confinement:** Import paths **MUST** satisfy the **workspace-confined Safe Relative Path** rule in Section 2.
2. **Portable Boundary Types:** Functions imported across different profiles **MUST** use VerifiedMark Core portable types (Section 5.1) or profile-declared ABI mappings (such as WIT, JSON, or FFI).
3. **Capability Attenuation:** Optional `(allow: <caps>)` further narrows the imported spec's effective capabilities at the import boundary; imported capabilities **MUST** remain within the consumer's effective `## Permissions`.
4. **Trust Propagation, Federation Evidence & Fail-Closed Resolution:** Cross-profile trust separates **proof-only** imports from **executable** imports using structured per-subject verification evidence (`evidence` in `verifiedmark-report/0.3` supplied by a trusted orchestrator or sibling `<spec>.verified.json` sidecar; see `ORACLE.md` §1.3):
   - **Proof-only import:** A consumer **MAY** assume an imported foreign spec's postconditions and `## Invariants` as axioms **ONLY** when trusted passing evidence has `eligible == true` and matches the foreign spec bytes (`spec_digest`), `core`, `profile`, `checked_inputs`, and compatible `effective_policy` (same `Overflow` mode by default unless verified mode-refinement evidence establishes the contract under the consumer's arithmetic semantics over admitted inputs, plus monotonic capability subset).
   - **Executable import:** When linking or executing a foreign artifact, the consumer **MUST** additionally validate `evidence[].artifact.digest` against the exact executable bytes being loaded and verify `artifact.abi` against the active Profile's boundary mapping. Source identity alone **MUST NOT** authorize executable linking.
   - Missing, untrusted, ambiguous, ineligible, stale, incompatible, failing, or cyclic cross-profile imports **MUST** fail closed at the `dependencies` stage.

---

## 11. Native Test Suites (`## Tests` & `## Expect Failure`)

Test specifications live in dedicated test files separate from production specs:

1. **`## Tests`:** Declares zero-argument test functions (`### \`test_name() -> bool\`` or `-> unit`) excluded from production exports and artifacts.
2. **`## Expect Failure`:** Declares a negative verification test asserting that an intentionally defective implementation fails at a specific pipeline stage:

```markdown
## Expect Failure
- Stage: `proof`
- Contains: `html_finish`
```

`Stage` **MUST** name one of the canonical pipeline stages defined in Section 12; an unrecognized stage name **MUST** be rejected at `parse`.

*Note:* A matching stage identifies where the expected defect was found.
A solver timeout, an `unknown` result, or runner resource exhaustion leaves
verification inconclusive. It cannot satisfy `## Expect Failure`.

---

## 12. Verification Pipeline & Diagnostic Contract

A conforming verifier **MUST** uphold the **Full-Count Verification Invariant**:
- Every generated proof obligation **MUST** be discharged by the solver (obligations generated == obligations proved; verifiers **MUST NOT** silently truncate, cap, or drop obligations).
- Every declared executable check (inline example rows, `#### Case:`, `#### Scenario:`, `#### Fuzz`, `#### Simulate`, `State Machine`, and `Sequence`) **MUST** execute on concrete `## Behavior` documents (declared checks == executed checks; verifiers **MUST NOT** silently skip checks and report success).
- Unhandled syntax, expressions, statements, or contract forms **MUST** fail closed rather than being ignored.

A conforming verifier **MUST** run gates in the following logical order, short-circuiting on failure (unless `## Expect Failure` matches):

1. `parse` — Parse specification and ancestor manifests; enforce monotonic ceilings, `- Unchecked:` rules, no silent prose, and balanced example-only `bool` coverage.
2. `dependencies` — Resolve dependencies, verify content hashes, enforce attenuation, and check `## Topology`.
3. `check` — Static type, ownership/nullability, and completeness checks.
4. `capabilities` — Enforce effective `## Permissions` across all functions.
5. `export` — Verify `## Behavior` signatures and spec-driven visibility.
6. `proof` — Overlay spec contracts and `## Invariants`; discharge all generated obligations via SMT solver (generated == proved).
7. `budget` — Enforce profile resource ceilings (if declared).
8. `scenario` — Execute all declared example tables, `#### Case`, `#### State Machine`, `## Sequence`, and `#### Fuzz` checks (declared == executed).
9. `simulate` — Execute all declared `#### Simulate` multi-seed sweeps and replay-determinism checks.
10. `vacuity` — Run trivial-stub non-vacuity checks (`true`/`false` for `bool`, `0` for integers, `""` for `string`/`bytes`) across non-`- Unchecked` `## Behavior` exports (Section 6.5).
11. `coverage` *(optional)* — Measure branch coverage of verified implementations against declared examples, fuzzing, scenarios, and simulations.
12. `mutation` *(optional)* — Run deterministic mutation completeness testing (killing mutants via SMT proofs and concrete checks, filtering equivalent mutants).

*Note on mutation:* Agreement on the proof domain establishes equivalence
only on that domain. If a declared concrete case distinguishes a mutant, it
counts as a kill. For example, with `Given n == 0`, the expressions `n + n`
and `n - n` agree for proofs. A row with `n = 1` and expected return `2`
still distinguishes them.

Machine-readable verification output (CLI `--json` or MCP tool responses) **MUST** conform to [`ORACLE.md` Section 1](./ORACLE.md#1-verification-report-json-contract-verifiedmark-report05) and [`schemas/verify-report.v0.5.schema.json`](./schemas/verify-report.v0.5.schema.json) (`verifiedmark-report/0.5`).

Toolchains exposing an MCP verification server **SHOULD** follow the optional oracle convention in [`ORACLE.md` Section 2](./ORACLE.md#2-optional-mcp-agent-oracle-interface-verifiedmark-oracle-mcp05) and [`schemas/oracle-mcp.v0.5.schema.json`](./schemas/oracle-mcp.v0.5.schema.json).
