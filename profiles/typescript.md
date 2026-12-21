# VerifiedMark TypeScript Profile (`verifiedmark-ts/0.3`)

- **Status:** Working Draft `v0.3` (Canonical Language Profile)
- **Profile ID:** `verifiedmark-ts/0.3`
- **Core Baseline:** `verifiedmark-core/0.4` ([Core specification](../SPEC.md))
- **Spec File Suffix:** `*.ts.v.md` / `*.js.v.md`
- **Manifest File:** `_directory.ts.v.md` (optional, at most one per directory)
- **Implementation Artifact:** Adjacent `<module>.ts` or `<module>.js` ES module
- **Extension Rules:** [Profile and extension guide](../EXTENSIONS.md)

[Portafilter](https://github.com/bradwestness/portafilter) implements this profile on `verifiedmark-core/0.4` for both TypeScript and checked JavaScript. Its [conformance status](https://github.com/bradwestness/portafilter/blob/main/docs/core-conformance.md) records verification coverage and open work.

## 1. Artifacts and signatures

A `<module>.ts.v.md` behavior specification pairs with the adjacent `<module>.ts` ES module. A `<module>.js.v.md` specification pairs with the adjacent checked JavaScript module, which declares its signature using `@param`, `@returns`, and `@typedef` JSDoc tags and passes the host checker under `checkJs`. Each named runtime function export MUST have a corresponding `## Behavior` signature with matching names, required parameters, and return type. Type-only declarations and private helpers are allowed; unlisted runtime exports fail at `export`. Verifiers MUST type-check the paired module and validate its emitted runtime exports before discharging its contracts.

TypeScript and checked JavaScript declarations may use a named function, an exported `const` initialized with a function expression or arrow function, or a local export list referencing a declared function. Module imports are closed over the verified workspace and use the declared interface or paired specification. An ancestor `_directory.ts.v.md` can establish monotonic `## Permissions`, `## Limits`, and `## Bindings` ceilings.

A `## Tests` specification pairs with a `<module>.ts` or `<module>.js` file containing zero-argument `bool` or `unit` test functions (including tests exercising `bigint`, `Uint8Array`, records, and virtual-host modules via workspace-confined imports), type-checked and executed in a sandboxed snapshot without altering production exports.

## 2. Type mapping and values

| Specification type | TypeScript / Checked JS representation |
| :--- | :--- |
| `unit` | `void` (`@returns {void}` in checked JS) |
| `bool`, `boolean` | `boolean` |
| `f64`, `number` | `number` |
| `string` | `string` |
| `int`, `i64` | `bigint`, constrained to the signed 64-bit domain at the boundary |
| `i32` | A local `type i32 = bigint` (or JSDoc `@typedef {bigint} i32`), constrained to the signed 32-bit domain |
| `bytes` | An ordinary, non-shared, non-detached `Uint8Array` viewed as a stable sequence of octets |
| named record (`T` / `mut T`) | A plain object with required own fields (`readonly` for immutable `T`; non-`readonly` for `mut T` with entry/exit `## Invariants`, `old(...)` pre-state references, and alias rejection) |
| `Array<i32\|i64>` / `List<i32\|i64>` | `readonly bigint[]` / `readonly i32[]` / `ReadonlyArray<T>` with bounds-checked indexing, `len`/`is_empty`/`forall`, and `buf(len_lo..=len_hi, val_lo..=val_hi)` fuzz generation |
| `Option<Record>` return | A union of the named record and `null` |
| named finite string domain | A local union of string literal types (TypeScript `type` or JSDoc `@typedef`) |

A numeric proof preserves JavaScript strict equality, where NaN is unequal to every value and signed zeros compare equal. String predicates operate on UTF-16 code units and preserve unpaired surrogates. Typed BigInt expressions preserve JavaScript arithmetic, including mixed-width `i32`+`i64` promotion/narrowing and division truncating toward zero, under Core's `unbounded`, `checked`, and `bv` overflow directives. Source operations can explicitly wrap with `BigInt.asIntN`. Reports serialize exact 64-bit integers and seeds without losing precision above `Number.MAX_SAFE_INTEGER`.

The byte model uses intrinsic length and index behavior. Byte equality in a contract compares contents; JavaScript reference equality on `Uint8Array` values cannot establish byte-content equality. A proof of a byte read establishes that the index is in bounds. A record shape excludes getters, accessors, and proxies. Input record invariants apply on entry; `mut T` parameters prove post-mutation invariants on exit and reject aliased mutable references. An optional return satisfies the inner invariant on every present branch. An absent branch returns `null` and matches `None` in the spec. Contract evaluation MUST establish presence before unwrapping `result`.

Under `## Limits`, TypeScript and checked JavaScript specs MAY declare `- Steps: <= <N>` or `- Operations: <= <N>` resource ceilings inherited monotonically across `_directory.ts.v.md` and `## Implements` and enforced deterministically at `stage: "budget"`.

## 3. Effects, state machines, and deterministic cases

Capabilities are checked against source behavior and the transitive import graph. Source functions in both TypeScript and checked JavaScript can receive explicitly typed ports for capabilities used in deterministic scenarios, sequences, and simulations. A port MUST have a confined virtual binding when a scenario runs, and verifiers MUST reject ambient host calls that capability checking cannot confine.

| Port | Binding |
| :--- | :--- |
| `Fetch` | Virtual Fetch input and response queue keyed by normalized method and URL |
| `Clock` | Deterministic clock returning epoch milliseconds |
| `Host` | Explicit capability methods for HTTP, clock, filesystem, database, stdio, subprocesses, and randomness (`dbGet`, `dbSet`, `dbDelete`, `fsRead`, `fsWrite`, `fsDelete`, `readStdin`, `write`, `writeStderr`, `procRun`, `random`, `now`, `fetch`). Ambient `Deno.Command` and `node:child_process` require Core `proc`. |

Scenario invocations may supply ordinary positional scalar values before a trailing `Host` parameter, or a string URL followed by `Fetch` and `Clock`. HTTP stays virtual after request normalization, and mismatched fixture lookups fail the scenario. For Core `fails with "<fault>"`, modeled thrown JavaScript/TypeScript `Error` objects match `err.code`, `err.name`, or `err.message`, settling the call for subsequent host assertions and `When` steps while unresolved virtual-host effects, violated preconditions, and harness errors **MUST NOT** satisfy `fails with`. Seeded cases (`#### Fuzz`, `#### Simulate`) isolate port state per run, support 64-bit seeds across both scalar and portable BigInt contracts, and verify deterministic replay on the first seed.

State machines (`## State Machine` with optional `- Verify:` or `#### State Machine`) bind finite string-literal union state and event domains (including `- Terminal check:`, `- Accepted:`, and `- Rejected:`). Interaction sequences (`## Sequence` / `#### Sequence`) execute across pure scalar, portable BigInt, and effectful virtual-host modules, check return values and `Note ...: stdout` assertions, and use explicit `participant Alias as workspace/module` bindings to disambiguate multi-module receivers.

Record and byte cases use Core table and `#### Case` syntax (`Some(Name { field: value })` for present optional records, and Core §8.2 spec-local `@file(...)` fixtures for text and raw bytes).

## 4. Federation and foreign receipts

Passing `verifiedmark-ts/0.3` verification reports emit `verifiedmark-report/0.4` with `digests` (`sha256:<64 hex>`) and per-subject `evidence[]` per `ORACLE.md` §1.3. Cross-profile `## Imports` validate trusted passing `verifiedmark-report/0.4` (or `0.3`) `evidence[]` entries (`passed == true`, `eligible == true`, matching `spec_digest`, `core`, `profile`, `checked_inputs`, and compatible `effective_policy`). Executable `.wasm` imports additionally validate an import-free WebAssembly artifact against `evidence[].artifact.digest` and `artifact.abi` over portable `bool`/`i32`/`i64` exports, failing closed at `dependencies` on absent, ineligible, policy-mismatched, stale, or substituted artifacts.

## 5. Conformance vectors

The [TypeScript and checked JavaScript vectors](../conformance/README.md#typescript-profile) cover portable BigInt arithmetic and simulations, immutable optional records, guarded payload access, unlisted export rejection, and checked JavaScript JSDoc signatures. The reference checker validates structure, and paired execution checks proof, export, scenario, and simulation verdicts.
