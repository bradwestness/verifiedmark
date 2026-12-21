# VerifiedMark Python Profile (`verifiedmark-python/0.3`)

- **Status:** Working Draft `v0.3` (Canonical Language Profile)
- **Profile ID:** `verifiedmark-python/0.3`
- **Core Baseline:** `verifiedmark-core/0.4` ([Core specification](../SPEC.md))
- **Extension Rules:** [Profile and extension guide](../EXTENSIONS.md)

[Antivenin](https://github.com/bradwestness/antivenin) implements this profile
for ordinary Python modules and tracks conformance in its [conformance matrix](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md).

## 1. Source and signatures

A `<module>.py.v.md` behavior specification pairs with the ordinary
`<module>.py` module beside it. Signature headings use Python function
signature syntax, including annotations, positional-only and keyword-only
parameters, and literal defaults. Exact parity includes parameter names,
kinds, defaults, and the return annotation. A blank example argument cell
omits a parameter with a default. An explicit `None` supplies a value.

### 1.1 Scalar module bindings

A verified module can bind a scalar with a single assignment to a simple
module-level name, such as `MAX_UNITS = 10`. The initializer MUST be a literal
built-in `bool`, `int`, `float`, `str`, `bytes`, or `None`. A leading minus is
allowed on integer and float literals. A verifier MUST reject computed
initializers, duplicate definitions, and any mutation or rebinding of these
module bindings in the checked program.

Reads MUST resolve to the same binding Python selects, including local name
shadowing. A verifier MUST establish that the binding is initialized before
its first read. Declare constants used by contract expressions and example
cells through Core's `## Constants` section.

### 1.2 Postponed annotations

A module MAY use the standalone directive `from __future__ import annotations`
in Python's future-import position. The same supported source annotation
grammar and signature parity apply when this directive is present. The
verifier MUST resolve annotations from the checked source before execution,
without evaluating annotation expressions or using runtime type-hint
resolution. Any concrete execution MUST preserve the checked module's
annotation mode.

### 1.3 Private helpers

A verifier MUST enforce the public interface declared by the specification.
Functions omitted from the specification are private to the checked module and
remain subject to the same permissions. A verifier that inlines private Python
functions MUST analyze the actual callee body with Python's call binding rules
and reject unresolved, rebound, or cyclic calls. Core modular-call obligations
also apply to calls through verified contracts.

## 2. Native value semantics

Plain Python `int` denotes an arbitrary-precision mathematical integer under
`unbounded` limits. An explicit `checked` or `bv` limit gives plain `int`
parameters and returns a signed 64-bit boundary. Use `i32` and `i64` in a spec
and `typing.Annotated[int, "i32"]` and `typing.Annotated[int, "i64"]` in the
implementation for explicit signed widths. A bit-vector contract specifies
wraparound. An implementation must produce that result using ordinary Python
operations. Integer contract division uses Python floor division. Python
`float` maps to Core `f64` with binary64 arithmetic and exact integer comparison.

Python `bool` denotes exact Boolean values. A claim about pure arithmetic
assumes the declared built-in types and applies to the modeled operators.
Python `str` maps to Core `string` and measures length in Unicode code points.
Python `bytes` is a sequence of unsigned octets. Python `None` maps to Core
`unit`. An annotation `T | None` denotes a tagged optional value with one absent
variant. Specs can test `value is None` or `value is not None`. Example tables
use `None` in nullable cells and use Core Boolean literals. A frozen standard-library dataclass
represents a named record, `enum.Enum` represents an enum, and a union of frozen
records represents a value with named variants. Record invariants hold across
imports of shared Python types and across nonempty optional and variant returns.

Verifiers MUST prove that an optional value is present on any path that uses
its payload. They MUST preserve Python's native evaluation semantics for the
operations they support. Unsupported host constructs remain subject to Core's
fail-closed rules.

### 2.1 Integer decoding from bytes

The built-in `int.from_bytes(payload, byteorder, *, signed=False)` accepts
an exact `bytes` payload in the portable profile. Pass the payload using the
positional argument or the Python keyword `bytes`, and supply `byteorder`
explicitly as the literal `"big"` or `"little"`. The optional keyword-only
`signed` argument MUST be a literal `True` or `False` when supplied.
Argument unpacking and computed byte order or signedness fall outside this
form. Verification MUST establish that `int` resolves to the built-in.

At each reachable call the verifier MUST prove that the payload has at most
eight bytes. Decode the first byte as most significant for `"big"` and the
last byte as most significant for `"little"`. Unsigned decoding interprets
each byte as an octet. Signed decoding uses two's complement across the
actual payload width. Either mode returns zero for an empty payload. The
decoded value MUST satisfy the applicable Core integer limits. See the
[Python definition of `int.from_bytes`](https://docs.python.org/3/library/stdtypes.html#int.from_bytes).

### 2.2 Record method name resolution

The portable subset excludes private-name mangling and implicit class cells
inside checked record methods. A verifier MUST reject names, attributes, and
parameter names starting with two underscores and ending with fewer than
two underscores in those methods. It MUST also reject `__class__` references
and any operation that depends on the implicit class cell, such as zero-argument
`super()`. These restrictions preserve the native binding of every accepted
reference. See the [Python rules for private names](https://docs.python.org/3/reference/expressions.html#private-name-mangling)
and [class creation](https://docs.python.org/3/reference/datamodel.html#creating-the-class-object).

## 3. Capability boundaries

Python implementations declare host capabilities with Core's `## Permissions`.
Under `Only: pure`, a verifier MUST account for the full reachable source and
reject any unresolved effect. Source inspection includes module initialization,
function defaults, and decorators. Verification MUST precede execution of any
implementation used for examples or scenarios.

Functions may declare these explicitly injected keyword-only capability ports.
The port names and annotations are part of the public signature. Callers supply
ordinary callables to the application. Scenario runners supply their own
controlled implementations.

| Capability | Python parameter | Behavior |
| :--- | :--- | :--- |
| `clock` | `clock: Callable[[], int]` | Reads UTC milliseconds since the Unix epoch. |
| `db` | `load: Callable[[int], int \| None]` | Reads a row by integer key. Absent rows return `None`. |
| `db` | `store: Callable[[int, int], None]` | Writes an integer row. |
| `rng` | `rand_int: Callable[[int, int], int]` | Draws an integer between inclusive bounds from the declared seed. |
| `db` | `db_get: Callable[[str], bytes \| None]` | Reads an optional byte payload by text key. |
| `db` | `db_put: Callable[[str, bytes], None]` | Writes a byte payload by text key. |
| `fs` | `fs_read: Callable[[str], bytes \| None]` | Reads a byte payload from a confined path. |
| `fs` | `fs_write: Callable[[str, bytes], None]` | Writes a byte payload to a confined path. |
| `http` | `http_request: Callable[[str, str, bytes], bytes \| None]` | Sends a method, URL, and body. A timeout returns `None`. |
| `http` | `http_status: Callable[[], int \| None]` | Reads the status of the last HTTP response. |
| `io` | `write_stdout: Callable[[bytes], None]` | Appends bytes to captured standard output. |
| `io` | `read_stdin: Callable[[], bytes]` | Reads bytes from virtual standard input. |
| `io` | `write_stderr: Callable[[bytes], None]` | Appends bytes to captured standard error. |
| `proc` | `proc_run: Callable[[str, list[str], bytes], tuple[int, bytes, bytes]]` | Invokes a confined virtual subprocess returning `(exit_code, stdout, stderr)`. Ambient `subprocess.*`, `os.system`, and `os.popen` require `proc`. |

A port's capability MUST be allowed by the effective spec permissions.
Verifiers MUST resolve a call to its declared port and check its invocation
arity and types. An unrestricted callable type alone grants no capability.

## 4. Deterministic scenarios

In addition to Core scenario vocabulary, Python scenarios can seed integer
rows with `db[7] = 1000`, start a row absent with `db[7] is absent`, and
check the corresponding state with `db[7] == 1000` or `db[7] is absent`.
`clock = "1970-01-01T00:00:00Z"` seeds the virtual clock. Durations in
`advance_clock(...)` advance the same clock in milliseconds. The virtual clock
rounds RFC3339 fractional instants down to the containing millisecond.

A scenario's call arguments omit the capability ports. The runner MUST create
fresh state for each scenario, reuse that state across steps, and confine
services to the declared virtual ports. Scenario checks establish the
specified executions. Core still requires proofs for any contracts the spec
declares.

Scenarios can seed the RNG with `seed = 7`. For Core `fails with "<fault>"`, modeled Python exceptions map to canonical fault names (`value_error`, `division_by_zero`, `key_error`, `runtime_error`, `overflow`, `index_error`, or the exception class name); unresolved virtual-host effects, violated preconditions, Wasm traps, and infrastructure errors **MUST NOT** satisfy `fails with`. In simulations the header supplies
the seed and the runner creates a fresh host per seed. The first seed is
replayed against its return values, stdout, and resource usage as required by
Core. Virtual host ports contribute their call trace and resulting host state
to that comparison.

## 5. Local composition

A directory can supply `_package.py.v.md` as its policy manifest. A Python
verifier MUST apply ancestor manifests outermost-first and reject any wider
descendant permission set. An omitted leaf policy inherits its ceiling.

A module-level `## Implements` entry identifies a local interface by its spec
title. A named entry identifies instance methods on a concrete dataclass.
Interfaces have a declaration file without a paired Python module. The concrete
module MUST prove the interface postconditions on the interface's admitted domain
and prove that its own preconditions hold on that entire domain.

A composition root can bind an interface to a concrete Python behavior module
or a qualified dataclass, using `module::ConcreteType`, with `## Bindings`.
A checked source import uses a normal Python import of the selected module, optionally
under the alias from `## Imports`. The verifier checks the same source snapshot
and requires the interface preconditions at each call. Record imports use a
regular `from module import Type` declaration backed by a verified module import. Cross-profile spec imports validate structured `verifiedmark-report/0.4` (or `0.3`) `evidence[]` receipts (requiring `passed == true`, `eligible == true`, matching `spec_digest`, `checked_inputs`, and compatible `effective_policy`). Executable `.wasm` imports additionally validate an import-free WebAssembly 1.0 artifact against `evidence[].artifact.digest` and `artifact.abi` over portable `bool`/`i32`/`i64` exports, failing closed at `dependencies` on absent, ineligible, policy-mismatched, stale, or substituted artifacts. Optional `coverage` and `mutation` enforcement thresholds (`ORACLE.md` §1.3) emit canonical `summary.branch_coverage` and `summary.mutation_completeness` metrics.
