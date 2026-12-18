# VerifiedMark TypeScript Profile (`verifiedmark-ts/0.1`)

- **Status:** Working Draft `v0.1` (Canonical Language Profile)
- **Profile ID:** `verifiedmark-ts/0.1`
- **Core Baseline:** `verifiedmark-core/0.2` ([Core specification](../SPEC.md))
- **Extension Rules:** [Profile and extension guide](../EXTENSIONS.md)

[Portafilter](https://github.com/bradwestness/portafilter) implements a subset
of this draft and reports partial Core execution conformance.

## 1. Artifacts and signatures

A `<module>.ts.v.md` behavior specification pairs with the adjacent
`<module>.ts` ES module. A `<module>.js.v.md` specification pairs with the
adjacent checked JavaScript module. The latter declares its signature using
`@param` and `@returns` JSDoc tags. Each named runtime function export has a
corresponding Behavior signature with matching names, required parameters, and
return type. Type-only declarations and private helpers are allowed. Verifiers
type-check the paired module and validate its emitted runtime exports before
discharging its contracts.

TypeScript declarations can use a named function or an exported constant
initialized with a function expression or arrow function. Module imports are
closed over the verified workspace and use the declared interface or paired
specification. An ancestor `_directory.ts.v.md` can establish permission and
limit ceilings.

## 2. Type mapping and values

| Specification type | TypeScript representation |
| :--- | :--- |
| `unit` | `void` |
| `bool`, `boolean` | `boolean` |
| `f64`, `number` | `number` |
| `string` | `string` |
| `int`, `i64` | `bigint`, constrained to the signed 64-bit domain at the boundary |
| `i32` | A local `type i32 = bigint` alias, constrained to the signed 32-bit domain |
| `bytes` | An ordinary, non-shared, non-detached `Uint8Array` viewed as a stable sequence of octets |
| named immutable record | A plain object with required own `readonly` fields |
| `Option<Record>` return | A union of the named immutable record and `null` |
| named finite string domain | A local union of string literal types |

A numeric proof preserves JavaScript strict equality, where NaN is unequal
to every value and signed zeros compare equal. String predicates operate on
UTF-16 code units and preserve unpaired surrogates. Typed BigInt expressions
preserve JavaScript arithmetic, including division truncating toward zero,
independently of the bounds imposed by Core's overflow directives. Source
operations can explicitly wrap with `BigInt.asIntN`.

The byte model uses intrinsic length and index behavior. Byte equality in a contract compares contents. JavaScript reference equality
on `Uint8Array` values cannot establish byte-content equality. A proof of a
byte read establishes that the index is in bounds. A record shape excludes
getters, accessors, and proxies, and its fields remain stable for the call.
Input record invariants apply on entry. An optional return satisfies the
inner invariant on every present branch. An absent branch may return `null`
and matches `None` in the spec. Contract evaluation may unwrap a present
result after establishing its presence on that path.

## 3. Effects and deterministic cases

Capabilities are checked against source behavior and the transitive import
graph. Source functions can receive explicitly typed ports for capabilities
used in deterministic scenarios. A port must have a confined virtual binding
when a scenario runs. A verifier must reject ambient host calls that its
capability checker cannot confine.

| Port | Binding |
| :--- | :--- |
| `Fetch` | Virtual Fetch input and response queue keyed by normalized method and URL |
| `Clock` | Deterministic clock returning epoch milliseconds |
| `Host` | Explicit capability methods for HTTP, clock, filesystem, database, stdout, and randomness |

Scenario invocations may supply ordinary positional scalar values before a
trailing `Host` parameter. In the separate `Fetch` and `Clock` form,
the verifier injects both after a string URL. HTTP stays virtual after
request normalization, and mismatched fixture lookups fail the scenario.
The spec may assert the observed method and text body. Seeded cases must
isolate the port state per run and support deterministic replay.

Record and byte cases use the Core table syntax. For a present optional
record, use `Some(Name { field: value })`. For a byte file fixture, `@file(...)`
uses the exact bytes of a workspace-confined regular file. An interaction
sequence can use explicit `participant Alias as workspace/module` bindings
for checked modules. An otherwise unbound single receiver addresses the
local module, subject to Core sequence participant binding review.

## 4. Conformance vectors

The draft [profile vectors](../conformance/README.md) cover portable BigInt
arithmetic, immutable optional returns, and guarded payload access. Both
structural and execution verdicts are recorded because implementations need
real TypeScript source and a proof engine to check the execution vectors.
Unknown and unsupported rules fail explicitly under Core.
