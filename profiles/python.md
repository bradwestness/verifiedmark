# VerifiedMark Python Profile (`verifiedmark-python/0.1`)

- **Status:** Working Draft `v0.1` (Canonical Language Profile)
- **Profile ID:** `verifiedmark-python/0.1`
- **Core Baseline:** `verifiedmark-core/0.2` ([Core specification](../SPEC.md))
- **Extension Rules:** [Profile and extension guide](../EXTENSIONS.md)

## 1. Source and signatures

A `<module>.py.v.md` behavior specification pairs with the ordinary
`<module>.py` module beside it. Signature headings use Python function
signature syntax, including annotations, positional-only and keyword-only
parameters, and literal defaults. Exact parity includes parameter names,
kinds, defaults, and the return annotation. A blank example argument cell
omits a parameter with a default. An explicit `None` supplies a value.

A verifier MUST enforce the public interface declared by the specification.
Module-private helpers use underscore-prefixed names and remain subject to the
same permissions. A verifier that inlines private Python functions MUST analyze
the actual callee body with Python's call binding rules and reject unresolved,
rebound, or cyclic calls. Core modular-call obligations also apply to calls
through verified contracts.

## 2. Native value semantics

Python `int` denotes an arbitrary-precision mathematical integer. `bool`
denotes exact Boolean values. A claim about pure arithmetic assumes the
declared built-in types and applies to the modeled built-in operator semantics.
Python `str` maps to Core `string` and measures length in Unicode code points.
Python `bytes` is a sequence of unsigned octets. Python `None` maps to Core
`unit`. An annotation `T | None` denotes a tagged optional value with one absent
variant. Specs can test
`value is None` or `value is not None`. Example tables use `None` in nullable
cells and use Core Boolean literals.

Verifiers MUST prove that an optional value is present on any path that uses
its payload. They MUST preserve Python's native evaluation semantics for the
operations they support. Unsupported host constructs remain subject to Core's
fail-closed rules.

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

A port's capability MUST be allowed by the effective spec permissions.
Verifiers MUST resolve a call to its declared port and check its invocation
arity and types. An unrestricted callable type alone grants no capability.

## 4. Deterministic scenarios

In addition to Core scenario vocabulary, Python scenarios can seed integer
rows with `db[7] = 1000`, start a row absent with `db[7] is absent`, and
check the corresponding state with `db[7] == 1000` or `db[7] is absent`.
`clock = "1970-01-01T00:00:00Z"` seeds the virtual clock. Durations in
`advance_clock(...)` advance the same clock in milliseconds.

A scenario's call arguments omit the capability ports. The runner MUST create
fresh state for each scenario, reuse that state across steps, and confine
services to the declared virtual ports. Scenario checks establish the
specified executions. Core still requires proofs for any contracts the spec
declares.

Scenarios can seed the RNG with `seed = 7`. In simulations the header supplies
the seed and the runner creates a fresh host per seed. The first seed is
replayed against its return values, stdout, and resource usage as required by
Core. The integer clock, database, and RNG ports contribute their call trace
and resulting host state to that comparison.

## 5. Local composition

A directory can supply `_package.py.v.md` as its policy manifest. A Python
verifier MUST apply ancestor manifests outermost-first and reject any wider
descendant permission set. An omitted leaf policy inherits its ceiling.

A module-level `## Implements` entry can name a sibling interface by its spec
title. A sibling interface has a declaration file and an absent paired Python
artifact. The concrete module MUST prove the interface postconditions on the
interface's admitted domain and prove that its own preconditions hold on that
entire domain. Core's remaining composition and federation requirements apply
to a conformance claim.

Antivenin dogfoods this draft. Its partial implementation explicitly rejects
Core and profile constructs it cannot yet enforce. A draft profile entry does
not establish full Core conformance for an implementing tool.
