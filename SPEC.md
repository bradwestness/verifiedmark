# VerifiedMark Core Specification (`v0.1`)

**Status:** Release `v0.1` (Normative Specification)  
**Identifier:** `verifiedmark-core/0.1`  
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

### 1.1 Conformance Levels

A conforming VerifiedMark verifier **MUST** declare which level of Core `v0.1` it implements:

- **Core Level 1 (Contracts & Examples):** Sections 2, 3, 4.1 (`## Permissions`), 5.1 (Core types), 6 (`## Behavior` + BDD contracts + expression grammar + anti-cheat overlay), 7.1 (`## Limits` -> `Overflow`), 8.1 (inline GFM example tables), and 11 (verification pipeline & diagnostics).
- **Core Level 2 (Full Core):** Everything in Level 1 plus `## Constants`, `## Invariants`, `#### Case` & `@file(...)` fixtures, `#### Scenario` stateful host fixtures, `#### Fuzz`, `#### Simulate`, Executable Mermaid diagrams (Section 9), `## Interface` & `## Bindings` (Section 10), and `## Tests` + `## Expect Failure` (Section 11).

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
- `## Interface` — abstract contract-only interface (implementation artifact **MUST NOT** exist; bound via `## Bindings`).
- `## Tests` — test suite (`is_test_spec = true`, excluded from production exports).

---

## 4. Capability Boundaries (`## Permissions`)

`## Permissions` declares the least-privilege effect boundary of a module (or monotonic ceiling of a directory manifest). Every function in the implementation—including private helpers and transitively invoked dependencies—**MUST** remain within the effective capability set.

```markdown
## Permissions
- Only: `pure`
```

### 4.1 Directives

| Directive | Accepted Aliases | Semantics |
| :--- | :--- | :--- |
| `- Only: <list>` | — | Explicit allowlist **and** implicit denylist of all unlisted capabilities. |
| `- Allow: <list>` | `Allows` | Adds capabilities to the allowlist. |
| `- Deny: <list>` | `Denies`, `Forbid`, `Forbids` | Explicitly forbids capabilities (takes precedence over allow). |

A document **MUST NOT** declare duplicate `- Only:` directives, mix `- Only:` with `- Allow:`/`- Allows:`, or declare an empty capability list.

### 4.2 Standard Capability Vocabulary

| Canonical Capability | Accepted Aliases | Meaning |
| :--- | :--- | :--- |
| *(empty)* | `none`, `pure` | Strictly pure computation with zero host side effects. |
| `alloc` | `memory` | Deterministic bounded memory allocation. |
| `io` | `i/o` | Standard console input/output. |
| `alloc` + `io` | `console` | Convenience shorthand for `alloc, io`. |
| `clock` | `time` | Wall or monotonic clock access (virtualizable for deterministic testing). |
| `rng` | `random` | Seeded randomness. |
| `async` | — | Structured concurrency and task coordination. |
| `fs` | `filesystem` | Path-confined filesystem access. |
| `http` | — | Outbound HTTP client or HTTP server capability. |
| `db` | `database` | Confined storage / database access. |
| `net` | `network`, `sockets` | Address-confined network sockets. |

Profiles **MAY** register additional capability tokens (see `EXTENSIONS.md`).

### 4.3 Monotonic Inheritance

When directory manifests are active, the verifier **MUST** compose ancestor manifests outermost-first before applying the leaf specification. A child manifest or leaf spec **MAY** narrow permissions (fewer allowed capabilities, more denied capabilities) and **MUST NOT** widen them. Omitting `## Permissions` on a leaf inherits the effective parent policy.

---

## 5. Types, Constants & Structural Invariants

### 5.1 Core Portable Types

Function signatures under `## Behavior` and `## Tests` **MUST** accept the following portable Core type names and aliases:

| Spec Type | Canonical Meaning |
| :--- | :--- |
| `bool` | Boolean (`true` / `false`). |
| `i32` | Signed 32-bit integer. |
| `int`, `i64` | Signed 64-bit integer (or host-default signed integer in a Profile). |
| `float`, `f64` | IEEE 754 64-bit floating point. |
| `bytes`, `text`, `string`, `str` | Byte sequence or UTF-8 string. |
| `unit`, `()` | Empty / void return value. |
| `TypeName` | Named struct, record, or enum declared in the module. |

Profiles **MAY** add host-specific types (such as `decimal`, `long`, `buf`, or qualified cross-module `ns::TypeName`).

### 5.2 `## Constants` *(Level 2)*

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

### 5.3 `## Invariants` *(Level 2)*

Declares structural invariants bound to named struct/record types:

```markdown
## Invariants
- `RingBuffer`: `0 <= count <= cap and cap > 0`
```

**Normative Semantics:**
1. Unqualified field names inside an invariant expression resolve to fields of the named type.
2. Every non-constant, non-enum-member identifier inside an invariant expression **MUST** resolve to a declared field of the named type; unknown or miscased field names and empty target types **MUST** fail verification (preventing vacuous proofs).
3. For **every function** in the module—exported functions, non-exported internal helpers, and downstream consumers importing the type—every input parameter of type `T` automatically assumes `T`'s invariant(s) on entry, and every return value or mutated (`mut`) parameter of type `T` automatically requires `T`'s invariant(s) to be proved on exit.
4. Referencing an unknown or ambiguous type name in `## Invariants` **MUST** fail verification.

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

### 6.2 BDD Contract Clauses

| Clause | Semantics | Logical Form |
| :--- | :--- | :--- |
| `- Given \`<expr>\`` | Precondition assumed on entry. | `requires(<expr>)` |
| `- Returns \`<expr>\`` | Unconditional postcondition proved on exit. | `ensures(<expr>)` |
| `- Then \`<op> <rhs>\`` | Shorthand postcondition on `result` (e.g., ``- Then `>= 0` ``). | `ensures(result <op> <rhs>)` |
| `- When \`<cond>\`, returns \`<post>\`` | Conditional postcondition (`then` accepted as alias for `returns`). | `ensures(<cond> implies <post>)` |

### 6.3 Contract Expression Grammar & Precedence

From **highest** to **lowest** precedence:

| Prec. | Category | Syntax | Notes |
| :---: | :--- | :--- | :--- |
| 1 | Primary | `<int>`, `<decimal>`, `"<str>"`, `true`, `false`, `<ident>`, `(<expr>)`, `if <c> then <a> else <b>` | Plus built-in primitives below. |
| 2 | Postfix | `<expr>.<field>` | Struct/record field or enum member access (left-associative). |
| 3 | Unary | `!`, `not`, `-` | Logical negation and unary minus. |
| 4 | Multiplicative | `*`, `/`, `%` | Left-associative. |
| 5 | Additive | `+`, `-` | Left-associative. |
| 6 | Shift | `<<`, `>>` | Left-associative integer left shift and arithmetic right shift. |
| 7 | Bitwise AND | `&` | Left-associative integer bitwise AND (higher precedence than comparisons so `x & 1 == 0` parses as `(x & 1) == 0`). |
| 8 | Bitwise XOR | `^` | Left-associative integer bitwise XOR. |
| 9 | Bitwise OR | `\|` | Left-associative integer bitwise OR. |
| 10 | Ordering & Predicates | `<`, `<=`, `>`, `>=` (chainable); `<e> is [not] <Variant>`; `<e> between <lo> and <hi>` | Chained ordering comparisons (`0 <= x <= n`) desugar to `(0 <= x) and (x <= n)`. |
| 11 | Equality | `==`, `!=` (non-chaining) | Lower precedence than ordering so boolean equivalences like `is_positive(x) == x > 0` parse cleanly. |
| 12 | Conjunction | `and`, `&&` | Left-associative, short-circuiting. |
| 13 | Disjunction | `or`, `\|\|` | Left-associative, short-circuiting. |
| 14 | Implication | `implies`, `=>` | Right-associative, short-circuiting. |

**Built-In Contract Primitives:**

| Primitive | Semantics |
| :--- | :--- |
| `len(x)` | Non-negative length of a byte sequence, string, or indexed collection. |
| `tag(e)` | Zero-based discriminant index of an enum value. |
| `old(e)` | Pre-state value of a mutated parameter or field (valid in postconditions only). |
| `is(e, Variant)` | Functional form of `e is Variant`. |
| `load(buf, i)` / `load_u8(bytes, i)` | Indexed element or unsigned byte (`0..=255`) access. |
| `forall(i, lo, hi, body)` | Bounded universal quantifier: `body` holds for every integer `i` with `lo <= i < hi`. |

---

## 7. Verification Limits (`## Limits`)

`## Limits` configures formal arithmetic proof rules (and, via Profiles, runtime resource ceilings).

```markdown
## Limits
- Overflow: checked
```

### 7.1 Core Arithmetic Proof Mode (`Overflow`)

| Directive | Accepted Values | Semantics |
| :--- | :--- | :--- |
| `- Overflow:` *(aliases: `SMT mode`, `Arithmetic`)* | `checked` | Proves that signed integer arithmetic never overflows/underflows its bit width and that divisors are never zero. |
| | `unbounded` *(alias: `int`)* | Verifies contracts over mathematical unbounded integers. |

Profiles **MAY** define additional overflow modes (such as `bv64` / `wrapping`) and numeric resource ceilings (such as binary size, memory, or fuel), which **MUST** compose monotonically with ancestor manifests.

Unknown, empty, or duplicate `- Overflow:` directives **MUST** be rejected at parse time so typos can never silently degrade overflow checking to `unbounded`.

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

- Headers **MUST** name the function parameters plus `returns` (for non-`unit` functions), and **MAY** include `seed` (deterministic RNG/clock seed) and `stdout` (exact UTF-8 output).
- **Typed Cell Values:**
  - Integers: decimal or `0x`/`-0x` hex (optional `_` / `,` separators).
  - Decimals / floats: standard decimal notation (`19.99`, `-0.5`).
  - Booleans: `true`, `false`.
  - Strings / bytes: `"..."` (UTF-8), `'...'` (single-quoted UTF-8 where `"` requires no escaping, ideal for inline JSON/HTML), or `b"..."` (raw bytes) with escapes `\n`, `\r`, `\t`, `\0`, `\"`, `\'`, `\\`, `\|`, `\xNN`.
  - Lists / buffers: `[v1, v2, ...]`.
  - Enums: `Variant` or `Variant(arg1, ...)`.
  - Structs / records: `Type { field: val, ... }`, `{ field: val, ... }`, or positional `Type(arg1, ...)`.
  - Unit: `unit`.

### 8.2 Multi-Line `#### Case: <label>` & `@file(...)` Fixtures *(Level 2)*

````markdown
#### Case: escaped HTML payload
- `input`:
```text
<script>alert("x")</script>
```
- `returns`: `@file("fixtures/escaped.html")`
````

`@file("<rel-path>")` loads raw bytes relative to the specification directory. Path safety validation **MUST** apply everywhere `@file(...)` appears (including backtick-wrapped inline example table cells and lines with multiple `@file(...)` references): empty paths, leading/trailing spaces, control characters, drive qualifiers (`:`), absolute paths (`/` or `\`), and `..` parent-directory traversal **MUST** be rejected.

### 8.3 Stateful Host Scenarios (`#### Scenario: <label>`) *(Level 2)*

For functions with host capabilities (`db`, `fs`, `http`, `io`, `rng`, `clock`), `#### Scenario: <label>` declares deterministic pre-state setup, invocation arguments, and post-state assertions executed against virtualized host engines (zero mock glue code):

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
  - `http <METHOD> "<url>" -> <status> <bytes>` — registers a deterministic virtual HTTP response.
  - `http <METHOD> "<url>" -> timeout` — registers a deterministic virtual HTTP timeout failure.
  - `clock = "<rfc3339-utc>"` — sets the deterministic starting virtual UTC timestamp (e.g., `clock = "2026-01-01T00:00:00Z"`).
  - `seed = <int>` — optional deterministic RNG/clock seed.
- **Invocation (`- When ...`):**
  - `When \`<fn>(arg1, ...)\`` — invokes an exported function of the module (validating callee existence and arity). A scenario **MAY** contain multiple `- When ...` / `- Then ...` steps; all steps within a single `#### Scenario:` execute sequentially against the same persistent virtual host state (`db`, `fs`, `http` request log, and seeded RNG/clock).
  - `When \`advance_clock(<duration>)\`` — advances the virtual host clock by a non-negative duration literal using unit `ms`, `s`, `m`, or `h` (e.g., `500ms`, `30s`, `5m`, `1h`) between sequential `When` steps.
- **Post-state assertions (`- Then ...`):**
  - `returns == <val>` — exact typed return equality for the most recent `When` call.
  - `returns contains <bytes>` — byte-slice containment check on `bytes`/`text` returns.
  - `stdout == <bytes>` — exact captured UTF-8 stdout equality for the most recent `When` call.
  - `stdout contains <bytes>` — byte-slice / UTF-8 substring containment check on captured stdout for the most recent `When` call.
  - `db["<key>"] == <bytes>` / `db["<key>"] is absent` — post-invocation KV/database state.
  - `fs["<path>"] == <bytes>` / `fs["<path>"] is absent` — post-invocation filesystem state.
  - `http <METHOD> "<url>" was called` — asserts at least one matching outbound virtual HTTP request was dispatched.
  - `http <METHOD> "<url>" was called with <bytes>` — asserts a matching outbound virtual HTTP request was dispatched with exact request body `<bytes>`.
  - `http <METHOD> "<url>" was not called` — asserts no matching outbound virtual HTTP request was dispatched.

Both double-quoted (`"..."`) and single-quoted (`'...'`) UTF-8 string literals are accepted inside `#### Scenario:` clauses, supporting standard escape sequences (`\n`, `\r`, `\t`, `\0`, `\'`, `\"`, `\\`, `\xNN`, `\uXXXX`). Profiles **MAY** add domain-specific `When`, `Then`, or fault-injection directives (such as `Then status == <int>` for HTTP response envelopes or simulator-specific crash/fault clauses). Each `#### Scenario:` block **MUST** begin from a fresh, isolated virtual host state.

### 8.4 Deterministic Fuzz Properties (`#### Fuzz`) *(Level 2)*

```markdown
#### Fuzz (25 runs, `s`: bytes(0..=32), `k`: int(1..=25))
- `decrypt(encrypt(s, k), k) == s`
```

- Executes `N` deterministic seeded runs (`1 <= N <= 10,000`), always covering range endpoints.
- Standard generators: `int(lo..=hi)`, `bytes(lo..=hi)`, `ascii(lo..=hi)`, `buf(len_lo..=len_hi, val_lo..=val_hi)`.
- Failures **MUST** report the failing seed and concrete witness inputs.

### 8.5 Multi-Seed Chaos Simulation (`#### Simulate`) *(Level 2)*

```markdown
#### Simulate (50 seeds, seed_start: 1000)
- Given `clock = "2026-01-01T00:00:00Z"`
- Given `db["order:ord1"] = '{"paid":false}'`
- `run_broker(8, 25, 40, 20) == 8`
```

- Sweeps `N` sequential seeds (`1 <= N <= 10,000`, default `seed_start = 1`, `seed_start >= 0`, and `seed_start + N - 1 <= 2^63 - 1`); malformed headers, out-of-range bounds, seed-range overflow, or `#### Simulate` blocks with zero property bullets **MUST** be rejected at parse time.
- **Optional Pre-State (`- Given ...`):** A `#### Simulate` block **MAY** declare one or more `- Given \`...\`` bullets before its property expressions using the Section 8.3 setup grammar (excluding `seed = ...`, which is controlled by the `Simulate` header and **MUST** be rejected inside `#### Simulate`). Each seed executes from a fresh virtual host initialized with those `Given` bindings.
- **Profile Fault Injection:** Engine-specific chaos and durability fault-injection directives (such as torn writes, disk-full conditions, simulated crashes, latency distributions, or network partitions) are defined by language/runtime Profiles (`EXTENSIONS.md`) rather than Core Level 2. Any probabilistic profile fault **MUST** draw exclusively from the run's seeded virtual RNG so determinism is preserved.
- **Replay Determinism Gate:** The verifier **MUST** execute the first seed twice and assert identical return value, stdout, and resource usage.
- Failures **MUST** report the failing `seed` for single-seed deterministic replay.

---

## 9. Executable Mermaid Diagrams *(Level 2)*

All diagrams use standard ```` ```mermaid ```` fences so they render natively in Markdown viewers while serving as executable verification gates.

### 9.1 Closed-World State Machines (`stateDiagram-v2`)

State machines may be declared in two canonical placements:

1. **Function-bound (`#### State Machine`):** Nested directly under a transition function `### \`step(state: S, event: E) -> R\`` in `## Behavior`, with optional directives `- Terminal check: \`<fn>\``, `- Accepted: \`<Variant>\``, and `- Rejected: \`<Variant>\``.
2. **Module-level (`## State Machine`, alias `## States`):** At `H2` when a specification focuses on a single state machine, with an optional `- Verify: \`<fn>\`` directive binding the diagram to the transition function.

**Closed-World Verification Semantics:**
- Every diagram state and event **MUST** correspond 1-to-1 with the implementation's state/event enum definitions (no undocumented enum states or backdoor transitions).
- When `[*] --> Initial` and `Terminal --> [*]` markers are present, the verifier **SHOULD** check reachability and dead-end/livelock soundness.
- Every drawn `From --> To : Event` transition **MUST** be accepted and transition to `To`; every omitted `(State, Event)` pair **MUST** be rejected—verified either exhaustively via SMT proof or exhaustive Cartesian execution over `|State| x |Event|`.

### 9.2 Interaction Sequences (`## Sequence` / `#### Sequence`)

Uses `sequenceDiagram` with optional `- Seed: <N>`:
- Call: `A->>B: fn(args...)`
- Expected return: `B-->>A: <TypedVal | _ | any>`
- Optional stdout check: `Note ...: stdout "..."`.

### 9.3 Closed-World Dependency Topology (`## Topology`)

Uses `flowchart LR|RL|TB|TD|BT` with capability-labeled edges (`modA -->|alloc, io| modB`). Enforces closed-world parity with declared dependencies, rejects forbidden capabilities, and rejects cycles.

---

## 10. Spec-Only Interfaces & Compile-Time DI (`## Interface` & `## Bindings`) *(Level 2)*

VerifiedMark supports dependency inversion without runtime reflection or mock classes:

### 10.1 Spec-Only Interfaces (`## Interface`)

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

### 10.2 Compile-Time Bindings (`## Bindings`)

A directory manifest (such as `_plate.trn.v.md`) or composition root binds abstract interfaces to concrete `## Behavior` implementations via `## Bindings`:

```markdown
## Bindings
- `payments/gateway` = `payments/stub_gateway`
```

**Normative Conformance Rules:**
1. The left-hand target **MUST** resolve to a `## Interface` specification and the right-hand target **MUST** resolve to a concrete `## Behavior` module.
2. **Behavioral Subtyping Proof:** Before linking, the verifier **MUST** prove that the bound implementation:
   - stays within the interface's `## Permissions` ceiling,
   - exports every function declared in the interface with exact matching signature, and
   - satisfies every `Given` / `When` / `Returns` contract of the interface (via SMT proof overlay).
3. **Fail-Closed Unbound Interfaces:** Linking or executing a concrete module that depends on an unbound `## Interface` **MUST** fail at the `dependencies` stage.

---

## 11. Native Test Suites (`## Tests` & `## Expect Failure`) *(Level 2)*

Test specifications live in dedicated test files separate from production specs:

1. **`## Tests`:** Declares zero-argument test functions (`### \`test_name() -> bool\`` or `-> unit`) excluded from production exports and artifacts.
2. **`## Expect Failure`:** Declares a negative verification test asserting that an intentionally defective implementation fails at a specific pipeline stage:

```markdown
## Expect Failure
- Stage: `proof`
- Contains: `html_finish`
```

Standard stage names: `parse`, `dependencies`, `check`, `capabilities`, `export`, `proof`, `budget`, `scenario`, `simulate`.

---

## 12. Verification Pipeline & Diagnostic Contract

A conforming verifier **MUST** run gates in the following logical order, short-circuiting on failure (unless `## Expect Failure` matches):

1. `parse` — Parse specification and ancestor manifests; enforce monotonic ceilings.
2. `dependencies` — Resolve dependencies, verify content hashes, enforce attenuation, and check `## Topology`.
3. `check` — Static type, ownership/nullability, and completeness checks.
4. `capabilities` — Enforce effective `## Permissions` across all functions.
5. `export` — Verify `## Behavior` signatures and spec-driven visibility.
6. `proof` — Overlay spec contracts and `## Invariants`; discharge all obligations via SMT solver.
7. `budget` — Enforce profile resource ceilings (if declared).
8. `scenario` — Execute example tables, `#### Case`, `#### State Machine`, `## Sequence`, and `#### Fuzz`.
9. `simulate` — Execute `#### Simulate` multi-seed sweeps and replay-determinism checks.

Machine-readable verification output (CLI `--json` or MCP tool responses) **MUST** conform to [`schemas/verify-report.v0.1.schema.json`](./schemas/verify-report.v0.1.schema.json) (`schema_version`: `"verifiedmark-report/0.1"`), containing at minimum:
- `schema_version` (`"verifiedmark-report/0.1"`)
- `passed` (`boolean`)
- `diagnostics` (`array` of `{ stage, message, severity?, spec?, target?, line?, witness? }`; non-empty whenever `passed` is `false`, and containing zero `error` items whenever `passed` is `true`)
- optional top-level `stage` (`"ok"` on pass, or failing stage name), `message`, `witness`, `summary`, and `extensions`.

Toolchains that also expose an MCP verification server **SHOULD** follow the optional companion oracle tool convention in [`ORACLE.md`](./ORACLE.md) ([`schemas/oracle-mcp.v0.1.schema.json`](./schemas/oracle-mcp.v0.1.schema.json)).
