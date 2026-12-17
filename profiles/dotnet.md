# VerifiedMark .NET / C# Profile (`verifiedmark-dotnet/0.2`)

**Status:** Working Draft `v0.2` (Canonical Language Profile)  
**Profile ID:** `verifiedmark-dotnet/0.2`  
**Core Baseline:** [VerifiedMark Core `v0.2` (Level 1 & Level 2)](../SPEC.md)  
**Extension Rules:** [Profile & Extension Guide](../EXTENSIONS.md)

The **.NET / C# Profile** (`verifiedmark-dotnet/0.2`) defines standard, tool-agnostic VerifiedMark extensions for C# / .NET applications, mapping idiomatic .NET value types, `Nullable<T>`, records, enums, string predicates, checked and fixed-width bit-vector arithmetic, and `*.g.cs` diff-hiding conventions onto VerifiedMark Core `v0.2`.

Implementing toolchains (such as [Floorplan](https://github.com/bradwestness/Floorplan)) bind this profile to their concrete Roslyn analyzers, source generators, proof caches, and CLI runners.

---

## 1. Profile Identity & File Conventions

| Property | Normative Specification |
| :--- | :--- |
| **Profile ID** | `verifiedmark-dotnet/0.2` |
| **Core Baseline** | `verifiedmark-core/0.2` (Level 1 & Level 2) |
| **Specification File Suffix** | `*.cs.v.md` |
| **Implementation Artifact** | `<Name>.g.cs` (or `<Name>.*.g.cs`) |
| **PR Diff Hygiene** | `*.g.cs linguist-generated=true` in `.gitattributes` |
| **Analyzer Coverage Rule** | Conforming Roslyn analyzers MUST inspect generated/agent-owned `*.g.cs` implementations at full strictness (`GeneratedCodeAnalysisFlags.Analyze \| GeneratedCodeAnalysisFlags.ReportDiagnostics`). |

All non-negotiable invariants from [`EXTENSIONS.md`](../EXTENSIONS.md) apply strictly.

---

## 2. .NET / C# Host Types & SMT Semantics (Extension Point 2.1)

In addition to Core portable types (`bool`, `int`, `string`, enums, structs), `verifiedmark-dotnet/0.2` defines exact SMT-LIB2 semantics for idiomatic C# value types and string operations:

| C# / Spec Type | SMT-LIB2 Theory | Notes |
| :--- | :--- | :--- |
| `int` (`Int32`) | `Int` (or `(_ BitVec 32)` under `Overflow: bv32`) | Signed 32-bit integer; bounded to `[-2^31, 2^31 - 1]` under `Overflow: checked`. |
| `long` (`Int64`) | `Int` (or `(_ BitVec 64)` under `Overflow: bv64`) | Signed 64-bit integer; bounded to `[-2^63, 2^63 - 1]` under `Overflow: checked`. |
| `decimal` | Exact `Real` arithmetic | Base-10 decimal literals (`19.99`, `0.00`) proved without IEEE 754 binary rounding drift. Supports `decimal.Round` / `Math.Round(decimal, ...)` for constant digits `0..6` across all five `MidpointRounding` modes. |
| `string` | SMT-LIB2 `String` theory | `len(s)` denotes **UTF-16 code-unit length** (matching C# `string.Length`); per Core §6.3, verifiers lowering to SMT-LIB2 `(str.len s)` MUST discharge equivalence (e.g., BMP / `is_ascii(s)`) and fail closed on literals exceeding the solver alphabet. Supports Core string predicates `is_empty(s)`, `starts_with(s, p)`, `ends_with(s, p)`, `contains(s, p)`, `is_ascii(s)`, `is_ascii_printable(s)`, `is_ascii_alphanumeric(s)`, and `has_control_chars(s)`. C# lowering MUST enforce exact ordinal semantics (`StringComparison.Ordinal` or ordinal `char` overloads) and reject culture-sensitive or case-insensitive overloads fail-closed. |
| `char` | Integer Unicode UTF-16 code unit (`0..=65535`) | Supports C# `char` literals in contracts, ordinal string predicates, and tables. |
| `enum` | Bounded integer discriminant | Supports qualified (`OrderState.Paid`) and unqualified enum constants; counterexamples MUST decode back to C# enum member names. |
| `readonly record struct` | Scalarized per-field SMT variables | Referenced via dotted names (`order.Subtotal`, `result.Total`); example tables accept both named (`Summary { Tax: 10.00, Total: 110.00 }`), positional (`OrderSnapshot(1, 100.00, 0.00)`), and `default` literals. |
| `Nullable<T>` (`T?`) | Scalarized pair (`HasValue: Bool`, `Value: Sort(T)`) | Supported for faithfully modeled scalar value types (`bool`, `int`, `long`, `decimal`, `enum`). Contracts support `.HasValue`, `.Value`, `x == null`, `x != null`, and same-type `a == b` / `a != b` equality (rejecting bare scalar comparisons like `x > 0` or `x == 5` and mixed-type `a == b` fail-closed). Example tables accept `null` cells. |

### 2.1 `Nullable<T>` Verification Soundness Rules

When verifying C# implementations operating on `Nullable<T>`, a conforming `verifiedmark-dotnet/0.2` verifier MUST uphold the following C# runtime semantics:

1. **Dereference Safety (`InvalidOperationException`):** Every read of `x.Value` and every explicit unwrapping cast `(T)x` MUST emit a path-sensitive proof obligation requiring `x.HasValue == true` along all reachable paths (even when `Overflow: unbounded` or no explicit contract clauses are present).
2. **Short-Circuit & Lifted Operators:** Null-coalescing (`x ?? y`) MUST short-circuit evaluation of `y` under `not x.HasValue`. Lifted relational comparisons (`<`, `<=`, `>`, `>=`) MUST evaluate to `false` when either operand is `null` while still checking safety obligations on any non-null operand. Lifted `bool? &` and `bool? |` MUST follow ECMA-334 3-valued logic (`false & null == false`, `true | null == true`).
3. **Pattern Matching & Conversions:** `is null`, `is not null`, `is <const>`, `is <rel>`, narrowed `and` patterns (`is > 0 and < 10`, `is int v and > 0`), `is T v` / `is not T v` flow bindings, and exhaustive `switch` expressions MUST account for the `null` state. Narrowing, unsigned, floating-point, user-defined, and `Nullable<MyStruct>` conversions MUST fail closed unless exact range/wrapping semantics are modeled.

---

## 3. Checked Arithmetic & Bit-Vector Overflow Semantics (`## Limits`)

Under Core's `## Limits`, `verifiedmark-dotnet/0.2` supports both checked-overflow proving and fixed-width two's-complement bit-vector wrapping:

- **`- Overflow: checked`:** A conforming verifier MUST prove path-sensitive absence of:
  1. Signed 32-bit (`int`) and 64-bit (`long`) addition, subtraction, multiplication, and unary negation (`int.MinValue`, `long.MinValue`) overflow.
  2. Integer division and remainder by zero, plus `MinValue / -1` and `MinValue % -1`.
  3. Overflow along reachable branches only, respecting short-circuit `&&`/`||`, `??`, lifted nullable operand guards, and C# `switch` arm guards.
- **`- Overflow: bv32` / `- Overflow: bv64`:** Models `int` (`bv32`) or `long` (`bv64`) as exact two's-complement bit-vectors (`(_ BitVec 32)` / `(_ BitVec 64)`) supporting hexadecimal literals (`0x...`) and bitwise/shift operators (`&`, `|`, `^`, `~`, `<<`, `>>`, `>>>` with C# shift-count masking `& 31` / `& 63`). Division/remainder-by-zero, `MinValue / -1`, `MinValue % -1`, and explicit C# `checked(...)` blocks MUST still emit exact proof obligations, and counterexamples MUST decode back to signed C# integers.

---

## 4. C# State Machine Verification Signatures (`## States` / `#### State Machine`)

In addition to Core's closed-world `stateDiagram-v2` rules (determinism, reachability from `[*] --> Initial`, dead-end/livelock soundness when `--> [*]` terminals exist, and 1-to-1 C# `enum` completeness), `verifiedmark-dotnet/0.2` recognizes `- Verify: \`MethodName\`` under `## States` (or `## State Machine`) and supports exhaustive Z3 verification across four idiomatic C# transition signatures (including C# tuple and property-pattern `switch` expressions):

- `(TState, TState) -> bool`
- `(TState, TEvent) -> bool`
- `(TState, TEvent) -> TState`
- `(TState, TEvent) -> readonly record struct(bool, TState)`

---

## 5. Capability Confinement & Endpoint Security Contract (Extension Point 2.2)

For modules declaring `## Permissions` -> `- Only: \`pure\``, conforming `.NET` verifiers MUST statically forbid ambient side effects (filesystem, network, process, environment, wall-clock `DateTime.Now`, non-deterministic `Random.Shared`, static mutable state) across both hand-written and `*.g.cs` implementations of the verified pure spec type, while permitting pure value transformations and calls to other verified pure specs.

### 5.1 Per-Slice Capability Confinement

For capability-confined services and spec-bound slices (such as types marked with a spec attribute binding them to a `*.cs.v.md` specification whose `## Permissions` grants capabilities), conforming `.NET` analyzers MUST enforce the specification's `## Permissions` (`Only`, `Allow`/`Allows`, `Deny`/`Denies`/`Forbid`/`Forbids`) across:

- Direct interface names (for example, `IAlbumCatalog`, `IOrderRepository`) and canonical VerifiedMark capability categories (`db`, `http`, `clock`, `fs`, `net`, `io`, `rng`, `console`, `tenant`, plus `System.TimeProvider` mapped to `clock`).
- Constructor, method, property, indexer, field, generic-wrapper, array, tuple, type-parameter-constraint, and inherited-interface capability dependencies.
- Transitive spec-bound service dependencies and ambient BCL side-effect APIs (including `TimeProvider.System`, `new Random()`, method-group delegates, `File`/`Directory`, `HttpClient`, `Process`, and `Environment`).

### 5.2 Endpoint Authentication & Tenant Isolation Directives

Under `## Permissions`, `verifiedmark-dotnet/0.2` defines two optional ASP.NET Core security directives for slices exposed over HTTP (Minimal APIs and MVC controllers):

| Directive | Accepted Values | Normative Semantics |
| :--- | :--- | :--- |
| `- Auth:` | `none`, `anonymous` | No authentication required. |
| | `authenticated` | Endpoint (or enclosing `MapGroup` / controller hierarchy) MUST declare `.RequireAuthorization()` or `[Authorize]` and MUST NOT opt out via `.AllowAnonymous()`, `[AllowAnonymous]`, or `.WithMetadata(new AllowAnonymousAttribute())`. |
| | `policy:<Name>` | Endpoint MUST satisfy `authenticated` AND explicitly enforce authorization policy `<Name>` (`.RequireAuthorization("<Name>")`, `[Authorize(Policy = "<Name>")]`, or `[Authorize("<Name>")]`). |
| | `role:<Name>` | Endpoint MUST satisfy `authenticated` AND guarantee membership in role `<Name>` via single-role `[Authorize(Roles = "<Name>")]` or stacked `[Authorize]` attributes (comma-separated `[Authorize(Roles = "A, B")]` is OR-ed in ASP.NET Core and MUST NOT satisfy `role:B`). |
| `- Tenant:` | `none`, `optional` | No mandatory tenant-context derivation check. |
| | `required` | Endpoint handler MUST actively derive tenant identity from a trusted source (`ClaimsPrincipal`, `HttpContext.User`/`Items`/`RequestServices`, or a capability marked `tenant`) and MUST NOT pass untrusted request parameter or DTO `*TenantId*` values into the spec-bound service. |

Unknown, empty, or duplicate `- Auth:` or `- Tenant:` directives MUST be rejected at parse time. When a core library and web host are split across projects, conforming `.NET` toolchains SHOULD emit assembly-level permission metadata so downstream web hosts enforce `- Auth:` and `- Tenant:` without duplicating `*.cs.v.md` files.

---

## 6. Deterministic Simulation & Fault-Injection Extensions (Extension Point 2.3)

In addition to Core Level 2 `#### Scenario:` and `#### Simulate` virtual host clauses (`db`, `fs`, `http`, `stdout`, `clock`, `advance_clock(...)`, `seed`, and `#### Simulate` pre-state `- Given` bullets), `verifiedmark-dotnet/0.2` defines optional simulator-backed crash and fault-injection directives for deterministic .NET simulation engines (such as [Faultline](https://github.com/bradwestness/Faultline)):

- **Crash/Restart Step (`#### Scenario:`):**
  - `- When \`crash\`` — simulates an abrupt host crash and restart between sequential `When` steps: discards buffered/unflushed virtual filesystem writes and ephemeral in-memory service state while preserving durable flushed (`fsync`) files, then re-instantiates the service against the surviving virtual host state.
- **Fault-Injection Directives (`#### Scenario:` & `#### Simulate`):**
  - `- Fault \`http fail_rate = <0.0..=1.0>\`` — injects deterministic seeded transient HTTP failures at the specified probability.
  - `- Fault \`http latency = <min>..<max>\`` — injects seeded virtual network latency (`ms`, `s`, `m`, `h`) on virtual HTTP requests.
  - `- Fault \`fs disk_full = true|false\`` — simulates out-of-space (`ENOSPC`) write/flush failures on the virtual filesystem.
  - `- Fault \`fs torn_write_rate = <0.0..=1.0>\`` — configures probability that unflushed writes persist as partial torn prefixes across `When \`crash\``.
  - `- Fault \`fs latency = <min>..<max>\`` — configures seeded virtual disk I/O latency bounds.

All probabilistic `- Fault` directives MUST draw exclusively from the run's seeded virtual RNG so the Core Replay Determinism Gate stays bit-for-bit identical across runs and OSes.

---

## 7. Known Implementations

- **[Floorplan](https://github.com/bradwestness/Floorplan)** (`*.cs.v.md`, `dotnet fp`) — .NET 10+ Roslyn capability-confinement analyzer, source generator, Faultline virtual host runner, and Z3 verifier implementing `verifiedmark-core/0.2` (Level 1 & Level 2) + `verifiedmark-dotnet/0.2`. See [Floorplan Spec Format & Conformance](https://github.com/bradwestness/Floorplan/blob/main/docs/Spec-Format.md).
