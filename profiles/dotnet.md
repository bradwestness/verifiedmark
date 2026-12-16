# VerifiedMark .NET / C# Profile (`verifiedmark-dotnet/0.1`)

**Status:** Working Draft `v0.1` (Canonical Language Profile)  
**Profile ID:** `verifiedmark-dotnet/0.1`  
**Core Baseline:** [VerifiedMark Core `v0.1` (Level 1 + FSM)](../SPEC.md)  
**Extension Rules:** [Profile & Extension Guide](../EXTENSIONS.md)

The **.NET / C# Profile** (`verifiedmark-dotnet/0.1`) defines standard, tool-agnostic VerifiedMark extensions for C# / .NET applications, mapping idiomatic .NET value types, records, enums, string predicates, checked arithmetic, and `*.g.cs` diff-hiding conventions onto VerifiedMark Core `v0.1`.

Implementing toolchains (such as [Floorplan](https://github.com/bradwestness/Floorplan)) bind this profile to their concrete Roslyn analyzers, source generators, proof caches, and CLI runners.

---

## 1. Profile Identity & File Conventions

| Property | Normative Specification |
| :--- | :--- |
| **Profile ID** | `verifiedmark-dotnet/0.1` |
| **Core Baseline** | `verifiedmark-core/0.1` (Level 1 + Closed-World Mermaid `stateDiagram-v2` FSMs) |
| **Specification File Suffix** | `*.cs.md` |
| **Implementation Artifact** | `<Name>.g.cs` (or `<Name>.*.g.cs`) |
| **PR Diff Hygiene** | `*.g.cs linguist-generated=true` in `.gitattributes` |
| **Analyzer Coverage Rule** | Conforming Roslyn analyzers MUST inspect generated/agent-owned `*.g.cs` implementations at full strictness (`GeneratedCodeAnalysisFlags.Analyze \| GeneratedCodeAnalysisFlags.ReportDiagnostics`). |

All non-negotiable invariants from [`EXTENSIONS.md`](../EXTENSIONS.md) apply strictly.

---

## 2. .NET / C# Host Types & SMT Semantics (Extension Point 2.1)

In addition to Core portable types (`bool`, `int`, `string`, enums, structs), `verifiedmark-dotnet/0.1` defines exact SMT-LIB2 semantics for idiomatic C# value types and string operations:

| C# / Spec Type | SMT-LIB2 Theory | Notes |
| :--- | :--- | :--- |
| `int` (`Int32`) | `Int` (bounded to `[-2^31, 2^31 - 1]` under `Overflow: checked`) | Signed 32-bit integer. |
| `long` (`Int64`) | `Int` (bounded to `[-2^63, 2^63 - 1]` under `Overflow: checked`) | Signed 64-bit integer. |
| `decimal` | Exact `Real` arithmetic | Base-10 decimal literals (`19.99`, `0.00`) proved without IEEE 754 binary rounding drift. |
| `string` | SMT-LIB2 `String` theory | Supports built-in contract predicates `len(s)`, `starts_with(s, p)`, `ends_with(s, p)`, and `contains(s, p)`. |
| `char` | Integer Unicode UTF-16 code unit (`0..=65535`) | Supports C# `char` literals in contracts and tables. |
| `enum` | Bounded integer discriminant | Supports qualified (`OrderState.Paid`) and unqualified enum constants; counterexamples MUST decode back to C# enum member names. |
| `readonly record struct` | Scalarized per-field SMT variables | Referenced via dotted names (`order.Subtotal`, `result.Total`); example tables accept both named (`Summary { Tax: 10.00, Total: 110.00 }`) and positional (`OrderSnapshot(1, 100.00, 0.00)`) record literals. |

---

## 3. Checked Arithmetic & Overflow Semantics (`## Limits`)

Under Core's `## Limits` -> `- Overflow: checked`, a conforming `verifiedmark-dotnet/0.1` verifier MUST prove path-sensitive absence of:
1. Signed 32-bit (`int`) and 64-bit (`long`) addition, subtraction, multiplication, and unary negation (`int.MinValue`, `long.MinValue`) overflow.
2. Integer division and remainder by zero, plus `MinValue / -1` and `MinValue % -1`.
3. Overflow along reachable branches only, respecting short-circuit `&&`/`||` and C# `switch` arm guards.

---

## 4. C# State Machine Verification Signatures (`## States` / `#### State Machine`)

In addition to Core's closed-world `stateDiagram-v2` rules (determinism, reachability from `[*] --> Initial`, dead-end/livelock soundness when `--> [*]` terminals exist, and 1-to-1 C# `enum` completeness), `verifiedmark-dotnet/0.1` recognizes `- Verify: \`MethodName\`` under `## States` (or `## State Machine`) and supports exhaustive Z3 verification across four idiomatic C# transition signatures (including C# tuple and property-pattern `switch` expressions):

- `(TState, TState) -> bool`
- `(TState, TEvent) -> bool`
- `(TState, TEvent) -> TState`
- `(TState, TEvent) -> readonly record struct(bool, TState)`

---

## 5. Capability Confinement Contract (Extension Point 2.2)

For modules declaring `## Permissions` -> `- Only: \`pure\``, conforming `.NET` verifiers MUST statically forbid ambient side effects (filesystem, network, process, environment, wall-clock `DateTime.Now`, non-deterministic `Random.Shared`, static mutable state) across both hand-written and `*.g.cs` implementations of the verified core type, while permitting pure value transformations and calls to other verified pure cores.

---

## 6. Known Implementations

- **[Floorplan](https://github.com/bradwestness/Floorplan)** (`*.cs.md`, `dotnet fp`) — .NET 10+ Roslyn capability-confinement analyzer, source generator, and Z3 verifier implementing `verifiedmark-core/0.1` (Level 1 + FSM) + `verifiedmark-dotnet/0.1`. See [Floorplan Conformance & Bindings](https://github.com/bradwestness/Floorplan/blob/main/docs/VerifiedMark-Profile.md).
