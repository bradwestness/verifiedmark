# VerifiedMark .NET / C# Profile (`verifiedmark-dotnet/0.5`)

**Status:** Working Draft `v0.5` (Canonical Language Profile)  
**Profile ID:** `verifiedmark-dotnet/0.5`  
**Core Baseline:** `verifiedmark-core/0.5` ([`SPEC.md`](../SPEC.md))  
**Extension Rules:** [Profile & Extension Guide](../EXTENSIONS.md)

The **.NET / C# Profile** (`verifiedmark-dotnet/0.5`) defines standard, tool-agnostic VerifiedMark extensions for C# / .NET applications, mapping idiomatic .NET value types, `Nullable<T>`, records, enums, string predicates, checked and fixed-width bit-vector arithmetic, spec-driven public visibility, and `*.g.cs` diff-hiding conventions onto VerifiedMark Core `v0.5`.

Implementing toolchains (such as [Floorplan](https://github.com/bradwestness/Floorplan)) bind this profile to their concrete Roslyn analyzers, source generators, proof caches, and CLI runners.

---

## 1. File Conventions & Analyzer Rules

| Property | Normative Specification |
| :--- | :--- |
| **Specification File Suffix** | `*.cs.v.md` |
| **Implementation Artifact** | `<Name>.g.cs` (or `<Name>.*.g.cs`) |
| **PR Diff Hygiene** | `*.g.cs linguist-generated=true` in `.gitattributes` |
| **Analyzer Coverage Rule** | Conforming Roslyn analyzers MUST inspect `*.g.cs` implementations at full strictness (`GeneratedCodeAnalysisFlags.Analyze \| GeneratedCodeAnalysisFlags.ReportDiagnostics`). |

All non-negotiable invariants from [`EXTENSIONS.md`](../EXTENSIONS.md) apply strictly.

---

## 2. .NET / C# Host Types & SMT Semantics

Extends [Core portable types](../SPEC.md#51-core-portable-types) with:

| C# / Spec Type | SMT-LIB2 Theory | Notes |
| :--- | :--- | :--- |
| `int` (`Int32`) | `Int` (or `(_ BitVec 32)` under `Overflow: bv`) | Signed 32-bit integer; bounded to `[-2^31, 2^31 - 1]` under `Overflow: checked`. |
| `long` (`Int64`) | `Int` (or `(_ BitVec 64)` under `Overflow: bv`) | Signed 64-bit integer; bounded to `[-2^63, 2^63 - 1]` under `Overflow: checked`. |
| `decimal` | Exact `Real` arithmetic | Base-10 literals (`19.99`, `0.00`) without IEEE 754 binary rounding drift. Supports `decimal.Round` / `Math.Round(decimal, ...)` for constant digits `0..6` across all five `MidpointRounding` modes. |
| `string` | SMT-LIB2 `String` theory | `len(s)` denotes **UTF-16 code-unit length** (matching C# `string.Length`); see Core §6.3 for the portable string predicates and SMT-LIB2 length/alphabet soundness rule. Lowering MUST enforce ordinal semantics (`StringComparison.Ordinal` or ordinal `char` overloads) and reject culture-sensitive or case-insensitive overloads fail-closed. |
| `char` | Integer Unicode UTF-16 code unit (`0..=65535`) | Supports C# `char` literals in contracts, ordinal string predicates, and tables. |
| `enum` | Bounded integer discriminant | Supports qualified (`OrderState.Paid`) and unqualified enum constants; counterexamples MUST decode back to C# enum member names. |
| `readonly record struct` | Scalarized per-field SMT variables | Referenced via dotted names (`order.Subtotal`, `result.Total`); example tables accept both named (`Summary { Tax: 10.00, Total: 110.00 }`), positional (`OrderSnapshot(1, 100.00, 0.00)`), and `default` literals. |
| `Nullable<T>` (`T?`) | Scalarized pair (`HasValue: Bool`, `Value: Sort(T)`) | Supported for faithfully modeled scalar value types (`bool`, `int`, `long`, `decimal`, `enum`). Contracts support `.HasValue`, `.Value`, `x == null`, `x != null`, and same-type `a == b` / `a != b` equality (rejecting bare scalar comparisons like `x > 0` or `x == 5` and mixed-type `a == b` fail-closed). Example tables accept `null` cells. |

### 2.1 `Nullable<T>` Verification Soundness Rules

When verifying C# implementations operating on `Nullable<T>`, a conforming `verifiedmark-dotnet/0.4` verifier MUST uphold the following C# runtime semantics:

1. **Dereference Safety (`InvalidOperationException`):** Every read of `x.Value` and every explicit unwrapping cast `(T)x` MUST emit a path-sensitive proof obligation requiring `x.HasValue == true` along all reachable paths (even when `Overflow: unbounded` or no explicit contract clauses are present).
2. **Short-Circuit & Lifted Operators:** Null-coalescing (`x ?? y`) MUST short-circuit evaluation of `y` under `not x.HasValue`. Lifted relational comparisons (`<`, `<=`, `>`, `>=`) MUST evaluate to `false` when either operand is `null` while still checking safety obligations on any non-null operand. Lifted `bool? &` and `bool? |` MUST follow ECMA-334 3-valued logic (`false & null == false`, `true | null == true`).
3. **Pattern Matching & Conversions:** `is null`, `is not null`, `is <const>`, `is <rel>`, narrowed `and` patterns (`is > 0 and < 10`, `is int v and > 0`), `is T v` / `is not T v` flow bindings, and exhaustive `switch` expressions MUST account for the `null` state. Narrowing, unsigned, floating-point, user-defined, and `Nullable<MyStruct>` conversions MUST fail closed unless exact range/wrapping semantics are modeled.

---

## 3. C# Arithmetic & Bit-Vector Semantics (`## Limits`)

- **`- Overflow: checked`:** Proves path-sensitive absence of `int`/`long` `+`, `-`, `*`, and unary `-` overflow, plus division/remainder by zero and `MinValue / -1` / `MinValue % -1`, respecting short-circuit `&&`/`||`, `??`, lifted nullable operand guards, and C# `switch` arm guards.
- **`- Overflow: bv`:** Models each `int` as `(_ BitVec 32)` and each `long` as `(_ BitVec 64)` with hexadecimal literals and bitwise/shift operators (`&`, `|`, `^`, `~`, `<<`, `>>`, `>>>` using C# shift-count masking `& 31` / `& 63`). Division/remainder-by-zero, `MinValue / -1`, `MinValue % -1`, and explicit C# `checked(...)` blocks MUST still emit exact proof obligations, and counterexamples MUST decode back to signed C# integers.

---

## 4. C# State Machine Verification & Spec-Driven Public Visibility

In addition to Core §9.1 `## State Machine` / `#### State Machine` rules, `verifiedmark-dotnet/0.4` supports exhaustive Z3 verification across four idiomatic C# transition signatures (including tuple and property-pattern `switch` expressions):

- `(TState, TState) -> bool`
- `(TState, TEvent) -> bool`
- `(TState, TEvent) -> TState`
- `(TState, TEvent) -> readonly record struct(bool, TState)`

### 4.1 Public Boundary, Overloads & Partial Methods

1. **Explicit Transition Binding (`- Verify:`):** A module-level `## State Machine` `- Verify:` directive selects the C# transition method to verify against the diagram (including rejecting omitted transitions). That explicitly bound method **MAY** be `private` if it is not exposed as part of the type's public contract.
2. **Spec-Driven Public Visibility (`export`):** Every `public` ordinary method on a spec-bound `## Behavior` type is an export (even when no workspace caller references it) and **MUST** have a matching callable signature declared in `## Behavior`. An undeclared `public` method **MUST** fail at `export` after earlier gates (`parse`, `dependencies`, `check`, `capabilities`) succeed.
3. **Overloads & C# `partial` Methods:** Binding checks **MUST** resolve C# overloads by full parameter types (not merely arity or parameter names) and treat a C# `partial` method's defining and implementing declarations as a single method whose body is verified.
4. **Same-Project Consumer Isolation:** When a spec-bound producer fails `export` or `dependencies`, verified consumers—including sibling modules in the same C# project—**MUST NOT** rely on or inline that producer's operations during proof or execution. A permission-only shell without `## Behavior` constrains host capabilities for application code but cannot supply verified behavioral guarantees to callers.

---

## 5. Capability Confinement & Endpoint Security Contract

For modules declaring `## Permissions` -> `- Only: \`pure\``, conforming `.NET` verifiers MUST statically forbid ambient side effects (filesystem, network, process, environment, wall-clock `DateTime.Now`, non-deterministic `Random.Shared`, static mutable state) across both hand-written and `*.g.cs` implementations of the verified spec type, while permitting pure value transformations and calls to other verified pure specs.

### 5.1 Per-Slice Capability Confinement

For capability-confined services and spec-bound slices (types bound to a `*.cs.v.md` specification whose `## Permissions` grants capabilities), conforming `.NET` analyzers MUST enforce `## Permissions` (`Only`, `Allow`, `Deny`) across:

- Direct interface names (for example, `IAlbumCatalog`, `IOrderRepository`), Core capabilities (Core §4.2), the `.NET`-specific `tenant` token, and `System.TimeProvider` (mapped to `clock`).
- Constructor, method, property, indexer, field, generic-wrapper, array, tuple, type-parameter-constraint, and inherited-interface capability dependencies.
- Transitive spec-bound service dependencies and ambient BCL side-effect APIs (including `TimeProvider.System`, `new Random()`, method-group delegates, `File`/`Directory`, `HttpClient`, `System.Diagnostics.Process` mapped to Core `proc`, `Console.In`/`Console.Out`/`Console.Error` mapped to Core `io`, and `Environment`).

### 5.2 Endpoint Authentication & Tenant Isolation Directives

Under `## Permissions`, `verifiedmark-dotnet/0.4` defines two optional ASP.NET Core security directives for slices exposed over HTTP (Minimal APIs and MVC controllers):

| Directive | Accepted Values | Normative Semantics |
| :--- | :--- | :--- |
| `- Auth:` | `none` | No authentication required. |
| | `authenticated` | Endpoint (or enclosing `MapGroup` / controller hierarchy) MUST declare `.RequireAuthorization()` or `[Authorize]` and MUST NOT opt out via `.AllowAnonymous()`, `[AllowAnonymous]`, or `.WithMetadata(new AllowAnonymousAttribute())`. |
| | `policy:<Name>` | Endpoint MUST satisfy `authenticated` AND explicitly enforce authorization policy `<Name>` (`.RequireAuthorization("<Name>")`, `[Authorize(Policy = "<Name>")]`, or `[Authorize("<Name>")]`). |
| | `role:<Name>` | Endpoint MUST satisfy `authenticated` AND guarantee membership in role `<Name>` via single-role `[Authorize(Roles = "<Name>")]` or stacked `[Authorize]` attributes (comma-separated `[Authorize(Roles = "A, B")]` is OR-ed in ASP.NET Core and MUST NOT satisfy `role:B`). |
| `- Tenant:` | `none` | No mandatory tenant-context derivation check. |
| | `required` | Endpoint handler MUST actively derive tenant identity from a trusted source (`ClaimsPrincipal`, `HttpContext.User`/`Items`/`RequestServices`, or a capability marked `tenant`) and MUST NOT pass untrusted request parameter or DTO `*TenantId*` values into the spec-bound service. |

Unknown, empty, or duplicate `- Auth:` or `- Tenant:` directives MUST be rejected at parse time. When a core library and web host are split across projects, conforming `.NET` toolchains SHOULD emit assembly-level permission metadata so downstream web hosts enforce `- Auth:` and `- Tenant:` without duplicating `*.cs.v.md` files.

---

## 6. Deterministic Simulation & Fault-Injection Extensions (Extension Point 2.3)

In addition to Core `#### Scenario:` and `#### Simulate` virtual host clauses (`db`, `fs`, `http`, `proc`, `stdin`, `stdout`, `stderr`, `clock`, `advance_clock(...)`, `seed`, and `#### Simulate` pre-state `- Given` bullets), `verifiedmark-dotnet/0.4` defines optional simulator-backed crash and fault-injection directives for deterministic .NET simulation engines (such as [Faultline](https://github.com/bradwestness/Faultline)):

- **Crash/Restart Step (`#### Scenario:`):**
  - `- When \`crash\`` — simulates an abrupt host crash and restart between sequential `When` steps: discards buffered/unflushed virtual filesystem writes and ephemeral in-memory service state while preserving durable flushed (`fsync`) files, then re-instantiates the service against the surviving virtual host state.
- **Fault-Injection Directives (`#### Scenario:` & `#### Simulate`):**
  - `- Fault \`http fail_rate = <0.0..=1.0>\`` — injects deterministic seeded transient HTTP failures at the specified probability.
  - `- Fault \`http latency = <min>..<max>\`` — injects seeded virtual network latency (`ms`, `s`, `m`, `h`) on virtual HTTP requests.
  - `- Fault \`fs disk_full = true|false\`` — simulates out-of-space (`ENOSPC`) write/flush failures on the virtual filesystem.
  - `- Fault \`fs torn_write_rate = <0.0..=1.0>\`` — configures probability that unflushed writes persist as partial torn prefixes across `When \`crash\``.
  - `- Fault \`fs latency = <min>..<max>\`` — configures seeded virtual disk I/O latency bounds.

All probabilistic `- Fault` directives MUST draw exclusively from the run's seeded virtual RNG so the Core Replay Determinism Gate stays bit-for-bit identical across runs and OSes.

- **Modeled Scenario Faults (`fails with "<fault>"`):** Standard and domain C# exceptions thrown during a `#### Scenario:` invocation match canonical snake_case fault names (for example, `invalid_operation`, `argument`, `argument_out_of_range`, `key_not_found`, `divide_by_zero`, `overflow`) or the exception type name, settling the call for subsequent virtual-host checks and later `When` steps. Precondition violations (`- Given` / generated guard failures), simulator/budget exhaustion, and infrastructure errors **MUST NOT** satisfy `fails with`.
