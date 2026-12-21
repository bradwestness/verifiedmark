# VerifiedMark Go Profile (`verifiedmark-go/0.3`)

- **Status:** Working Draft `v0.3`
- **Profile ID:** `verifiedmark-go/0.3`
- **Core Baseline:** `verifiedmark-core/0.4` ([Core specification](../SPEC.md))
- **Spec File Suffix:** `*.go.v.md`
- **Manifest File:** `_*.go.v.md` (optional, at most one per directory)
- **Implementation Artifact:** Adjacent `<name>.go` or `<name>_test.go`

[Storeypole](https://github.com/bradwestness/storeypole) implements this profile on `verifiedmark-core/0.4`. Its [conformance matrix](https://github.com/bradwestness/storeypole/blob/main/CONFORMANCE.md) describes verification evidence and coverage.

## 1. Source and signatures

A `<name>.go.v.md` behavior specification binds to the adjacent `<name>.go` file. Check the active Go package under the selected build configuration. Every exported package-level function and exported method in that file MUST have exactly one behavior declaration in its paired specification, except a standard `Error() string` method on a custom error type (which is still checked for forbidden effects). The verifier MUST reject a declaration whose implementation is missing from the active build or defined in a different file. A Go `## Interface` specification declares a spec-only boundary under Core's interface rules and MUST NOT have a paired `.go` file.

Signature headings use Core's `Name(param: type) -> type` form. A method heading uses `Type::Method(receiver: Type, ...)` for a value receiver or `Type::Method(receiver: mut Type, ...)` for a mutable pointer receiver. The receiver comes first, followed by the method's parameters in Go declaration order. Parameter names bind the variables in the specification. Binding checks compare arity and types by position, including receiver and result types. The signature MUST be fixed and non-generic.

A `<name>_test.go.v.md` specification with `## Tests` binds to the adjacent `<name>_test.go` file. Each declared test function takes no arguments and returns `bool` or `unit`. A Boolean test passes when it returns `true`. A `unit` test passes when it completes successfully. Core's requirements for negative tests apply to `## Expect Failure`; solver timeouts or inconclusive results MUST NOT satisfy `## Expect Failure`.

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
| Named record | A defined struct type with scalar, `[]byte`, named enum, or nested record fields |
| Named enum | A defined signed integer type with distinct named constant values |

Type matching uses Go type identity. A Go `int` therefore fails to bind to the spec type `int`, including on 64-bit targets. String and byte lengths count bytes, including the individual bytes of a UTF-8 multibyte character. The default Go overflow mode is `checked` when no explicit mode is inherited or declared. Checked integer arithmetic MUST satisfy the declared width, and `bv` uses the declared width's two's-complement behavior. `unbounded` gives integer contract arithmetic mathematical integer semantics. Concrete execution uses Go values and their native operations.

### 2.1 Errors and typed nils

`(T, error)` binds an ordinary Go value and a trailing `error`. In postconditions, `result` names the value and `err` names the error. An `error` result on its own is named `result`. A table or case for `(T, error)` supplies both `returns` and `error`. A table or case for a single `error` result uses `returns`. Error cells use `nil` or `non_nil`, and contract comparisons test nilness of the interface.

Boxing any concrete value implementing `error` into the `error` interface preserves its dynamic type and yields a `non_nil` error, including constant typed-nil pointers (`(*E)(nil)`), non-constant typed-nil pointer variables, and custom pointer or value error structs (`&E{}`, `E{}`). Only an untyped `nil` interface value produces `err == nil`. A verifier MUST establish that it can model the error representation it encounters.

For a record returned as `(T, error)`, Core's wrapped-return invariant applies on the `err == nil` path.

### 2.2 Mutable records and invariants

`mut T` binds a non-nil `*T` where `T` is a named record. Its declared invariants apply on entry and exit and are evaluated under the specification's effective `Overflow` mode. Enum fields on records enforce declared enum domain membership on entry, exit, and mutation. Postconditions read the final fields through the argument name and entry values through `old`, such as `old(c.Count)`. Verification MUST account for aliased mutable arguments whenever they can affect a proof. The same rules apply to mutable receivers.

## 3. Policies, manifests, and limits

A Go module MAY place at most one `_*.go.v.md` directory manifest in any directory up to the enclosing `go.mod` or `go.work` root. Descendant specifications inherit `## Permissions`, `## Limits`, and `## Bindings` monotonically.

- **`Instructions` limit extension:** `## Limits` MAY declare `- Instructions: <N>` (a positive integer) to bound the conservative symbolic SSA instruction count of a verified function, enforced at the `budget` stage. Descendant manifests, leaf specs, implementations, and imports MUST monotonically narrow (`<=`) the declared instruction ceiling.
- **State machines (`(State, error)`):** Go state machines bind transition functions of the form `step(State, Event) -> (State, error)` where `err == nil` marks an accepted transition and `err != nil` marks a rejected transition, checked exhaustively across `|State| x |Event|`.

## 4. Capabilities and composition

Go source uses Core's capability names and monotonic policy rules. Verification MUST inspect every paired Go file and reachable helper, rejecting `cgo`, `//go:linkname`, `//go:cgo_*`, `//go:wasmimport`, package `init` functions, package variable initializers, mutable globals, and any unmodeled call or effect. Host operations used by deterministic scenarios MUST be mediated by the scenario's virtual host.

| Capability | Modeled Go operations (`verifiedmark-go/0.3`) |
| --- | --- |
| `alloc` | `errors.New` with literal text, heap allocation or boxing of non-zero-sized custom error structs, `string`/`[]byte` conversions, `strings.NewReader`, `io.ReadAll`, `encoding/hex.EncodeToString`, and allocating `fs`/`db` calls |
| `clock` | `time.Now().Unix()` against the virtual clock |
| `rng` | `math/rand/v2.Int64` and `math/rand/v2.Int64N` against the seeded generator |
| `io` | `os.Stdout.WriteString`, `os.Stderr.WriteString`, and `io.ReadAll(os.Stdin)` against captured virtual stdio |
| `fs` | `os.OpenRoot(".")` and `(*os.Root).ReadFile`, `WriteFile`, and `Close` against the virtual filesystem |
| `db` | `os.OpenRoot("db")` with hex-encoded keys and `(*os.Root).ReadFile`, `WriteFile`, and `Close` against the virtual key-value store |
| `http` | `net/http.Get`, `net/http.Head`, and `net/http.Post` with `strings.NewReader` bodies, `Response.StatusCode`, `Response.Body.Close()`, and `io.ReadAll(Response.Body)` against virtual HTTP fixtures |
| `net` | `net.Dial("tcp", addr)`, `net.Conn.Write`, `io.WriteString`, `io.ReadAll`, and `net.Conn.Close` against confined virtual TCP fixtures |
| `proc` | `os/exec.Command` / `os.StartProcess` against confined virtual subprocess fixtures |
| `async` | Deterministic single-threaded `context` (`Background`, `TODO`, `WithCancel`, `WithTimeout`, `WithDeadline`, `Err`) and `sync.WaitGroup` (`Add`, `Done`, `Wait`, `Go`) |

Imports, `## Topology`, `## Implements`, and `## Bindings` follow Core's workspace confinement and refinement rules. `## Expect Failure` applies to both `## Tests` suites and `## Behavior` negative specimens (which cannot be imported or bound). In `#### Scenario:`, `fails with "<fault>"` settles modeled constant-string Go panics (`panic("<fault>")`) so subsequent host assertions and `When` steps continue while ordinary `(T, error)` returns remain typed values and unexpected panics, unresolved effects, violated preconditions, and budget exhaustion **MUST NOT** satisfy `fails with`. Cross-package calls to imported Go functions and methods (including `mut` pointer receivers and `module::Type` bindings) MUST be verified modularly against the imported contract, checking preconditions at the call site and assuming only the imported postconditions and invariants. Cross-profile foreign imports validate structured `verifiedmark-report/0.4` (or `0.3`) `evidence[]` receipts (`passed == true`, `eligible == true`, matching `spec_digest`, `checked_inputs`, and compatible `effective_policy`); executable `.wasm` imports additionally validate import-free WebAssembly 1.0 binaries against `evidence[].artifact.digest` and `artifact.abi` (`wasm-core-v1`) over portable `bool`/`i32`/`i64`/`unit` exports. Passing Go verification reports emit `verifiedmark-report/0.4` with `digests` and `evidence[]` per `ORACLE.md` §1.3.

## 5. Conformance vectors

The [Go vectors](../conformance/README.md#go-profile) pair Markdown specifications with Go source. They exercise fixed-width bindings, trailing error results, typed nils and custom error structs, byte length, mutation of named records, and capability confinement. The expected report stages distinguish source binding, capability, and contract proof failures.
