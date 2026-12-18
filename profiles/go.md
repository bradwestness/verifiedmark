# VerifiedMark Go Profile (`verifiedmark-go/0.1`)

- **Status:** Working Draft `v0.1`
- **Profile ID:** `verifiedmark-go/0.1`
- **Core Baseline:** `verifiedmark-core/0.2` ([Core specification](../SPEC.md))
- **Spec File Suffix:** `*.go.v.md`
- **Manifest File:** `_*.go.v.md` (optional, at most one per directory)
- **Implementation Artifact:** Adjacent `<name>.go` or `<name>_test.go`

[Storeypole](https://github.com/bradwestness/storeypole) implements a subset of the Go profile and Core verification stages. Its [conformance matrix](https://github.com/bradwestness/storeypole/blob/main/CONFORMANCE.md) describes coverage.

## 1. Source and signatures

A `<name>.go.v.md` behavior specification binds to the adjacent `<name>.go` file. Check the active Go package under the selected build configuration. Every exported package-level function in that package MUST have exactly one behavior declaration in its paired file's specification. The verifier MUST reject a declaration whose implementation is missing from the active build or defined in a different file. A Go `Interface` specification declares a spec-only boundary under Core's interface rules.

Signature headings use Core's `Name(param: type) -> type` form. A method heading uses `Type::Method(receiver: Type, ...)` for a value receiver or `Type::Method(receiver: mut Type, ...)` for a mutable pointer receiver. The receiver comes first, followed by the method's parameters in Go declaration order. Parameter names bind the variables in the specification. Binding checks compare arity and types by position, including receiver and result types. The signature MUST be fixed and non-generic.

A `<name>_test.go.v.md` specification with `## Tests` binds to the adjacent `<name>_test.go` file. Each declared test function takes no arguments and returns `bool` or `unit`. A Boolean test passes when it returns `true`. A `unit` test passes when it completes successfully. Core's requirements for negative tests apply to `## Expect Failure`.

## 2. Go values

| Spec type | Go representation |
| --- | --- |
| `bool` | `bool` |
| `i32` | `int32` |
| `i64`, `int` | `int64` on every build target |
| `f64` | `float64` with IEEE 754 binary64 semantics |
| `string` | Go `string`, measured and compared as bytes |
| `bytes` | `[]byte`, measured and compared as bytes |
| `unit` | No result values |
| `error` | The predeclared Go `error` interface |
| Named record | A defined struct type in the checked package |
| Named enum | A defined signed integer type with distinct named constant values |

Type matching uses Go type identity. A Go `int` therefore fails to bind to the spec type `int`, including on 64-bit targets. String length counts bytes, including the individual bytes of a UTF-8 multibyte character. The default Go overflow mode is `checked` when no explicit mode is inherited or declared. Checked integer arithmetic MUST satisfy the declared width, and `bv` uses the declared width's two's-complement behavior. `unbounded` gives integer contract arithmetic mathematical integer semantics. Concrete execution uses Go values and their native operations.

### 2.1 Errors

`(T, error)` binds an ordinary Go value and a trailing `error`. In postconditions, `result` names the value and `err` names the error. An `error` result on its own is named `result`. A table or case for `(T, error)` supplies both `returns` and `error`. A table or case for a single `error` result uses `returns`. Error cells use `nil` or `non_nil`, and contract comparisons test nilness of the interface. A typed nil in a non-nil interface is a non-nil error. A verifier MUST establish that it can model the error representation it encounters.

For a record returned as `(T, error)`, Core's wrapped-return invariant applies on the `err == nil` path.

### 2.2 Mutable records

`mut T` binds a non-nil `*T` where `T` is a named record. Its declared invariants apply on entry and exit. Postconditions read the final fields through the argument name and entry values through `old`, such as `old(c.Count)`. Verification MUST account for aliased mutable arguments whenever they can affect a proof. The same rules apply to mutable receivers.

## 3. Capabilities and composition

Go source uses Core's capability names and monotonic policy rules. A directory manifest applies to descendant Go specifications. Verification MUST check the effective policy against reachable behavior, including calls through private helpers. Host operations used by deterministic scenarios MUST be mediated by the scenario's virtual host. An unresolved call, effect, or value mapping MUST fail closed whenever it is needed for verification.

Imports and interface bindings follow Core's workspace confinement and refinement rules. A verifier MUST resolve the selected Go artifact and enforce the imported preconditions. Executable cross-profile calls require a compatible ABI under Core's federation rules. A verification report for a foreign artifact supplies attestation evidence about that artifact.

## 4. Conformance vectors

The [Go vectors](../conformance/README.md#go-profile) pair Markdown specifications with Go source. They exercise fixed-width bindings, trailing error results, byte length, and mutation of a named record. The expected report stages distinguish source binding failures from failed contract proofs.
