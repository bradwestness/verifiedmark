# Deterministic invocation and observation

Discussion draft for `verifiedmark-core/0.3`.
[HTTP counts (#67)](https://github.com/bradwestness/verifiedmark/issues/67) ·
[Invocation failures (#68)](https://github.com/bradwestness/verifiedmark/issues/68) ·
[Simulation results (#70)](https://github.com/bradwestness/verifiedmark/issues/70) ·
[Sequence participants (#45)](https://github.com/bradwestness/verifiedmark/issues/45) ·
[Fuzz endpoints (#43)](https://github.com/bradwestness/verifiedmark/issues/43)

## Shared execution rules

Scenarios, simulations, and Mermaid sequences use the same rules for executing
and observing one invocation. They keep their existing Markdown forms. Each
explicit invocation resolves a verified function, checks its preconditions,
and runs once. The runner can associate the outcome, stdout, and dispatched
virtual requests with that invocation. Each block keeps its existing isolation
and seed rules. Clock advancement and `.NET` crash steps stay distinct from
function invocations.

### Scenarios

- Add one exact HTTP request-count assertion with an explicit scope for the
  latest function invocation or the scenario so far. Reuse the current HTTP
  method and URL match rules. Count an attempt when the virtual HTTP port
  records its dispatch, including attempts that receive a fixture timeout.
  Advancing the clock leaves the latest invocation unchanged. An assertion
  requiring a latest invocation fails if none has run.
- A scenario can expect a named, modeled failure from the last invocation and
  inspect the same virtual host afterward. Settle the outcome before advancing
  to the next invocation. A mismatched failure or unexpected success fails the
  scenario. Post-failure assertions read the resulting host state. If the
  application requires rollback, assert that the state was restored.
- Profiles map supported exceptions or traps to stable fault names and define
  which modeled failures permit continuation. An ordinary returned error or
  rejected result remains a typed return value if the profile represents it
  that way. Infrastructure errors, unresolved effects, exhausted budgets,
  violated preconditions, and inconclusive proofs cannot satisfy a fault
  assertion.

### Simulation

Use an immutable local binding to capture one verified invocation result in a
seed. The name is fresh within the block and later properties can reference
its value. Clear all bindings and virtual host state before starting another
seed or replaying a seed. Replaying the first seed repeats each invocation
and checks the same outcomes, stdout, and resource observations.

For example, the two conditions can inspect the same dispatch attempt.

```markdown
#### Simulate (50 seeds)
- `let outcome = Dispatch("sim1")`
- `outcome == "delivered" or outcome == "retry"`
```

The binding needs no reassignment, branching statements, or extra declaration
section. Existing call expressions stay unchanged. Two explicit calls remain
two invocations even when the arguments are identical.

### State-machine bindings in .NET

An explicit `Verify:` selects the transition for the state-machine check.
The corresponding `## Behavior` declaration defines public access across
verified modules. The next .NET profile draft applies that rule to native
methods and overloads.
[.NET 0.3 visibility draft](dotnet-0.3-visibility.md)

### Mermaid sequences

Keep the implicit local-module binding for a single unbound receiver. When
there are multiple implementation receivers, bind each one explicitly to one
module in the already-resolved verified graph. Portafilter's
`participant Alias as workspace/module` form is an implementation to compare
against. Resolve the receiver before selecting the function. Reject missing or
ambiguous bindings and keep a reply and stdout assertion tied to the specific
call being checked. External callers shown for readability need no module
binding unless they receive a verified invocation.

### Fuzz run counts

Count endpoint samples within the declared run total. The focused Core 0.3
draft implements the agreed parse rule and fixtures. A single run is valid
only when it can cover all required endpoints. When a generator has two
distinct endpoints, require at least two runs. Cover each generator dimension
without taking the Cartesian product of all arguments. Use a deterministic
schedule that keeps sample identity and replay unambiguous. Existing generator
domains and contract preconditions still apply. If the declared domain and
preconditions make required coverage impossible, report that explicitly.
[Core 0.3 fuzz draft](https://github.com/bradwestness/verifiedmark/pull/77)

Published verifiers currently split three ways. For `int(6..=8)`, a
property false only at `6` and a property false only at `8` give the
following results when declared with one run. All six accept a one-run
`int(7..=7)` block.

| Verifier | False only at 6 | False only at 8 |
| --- | --- | --- |
| Terrane 0.2.0 | Fails at `tool` with an SMT witness | Passes |
| Floorplan 0.5.0 | Fails at `scenario` with a seeded witness | Passes |
| Plimsoll 0.2.0 | Fails at `scenario` with a seeded witness | Passes |
| Antivenin 0.1.1 | Fails at `scenario` with a seeded witness | Fails at `scenario` with a seeded witness |
| Storeypole 0.1.0 | Fails at `scenario` with a seeded witness | Fails at `scenario` with a seeded witness |
| Portafilter 0.1.0 | Rejects at `parse` | Rejects at `parse` |

Use `scripts/check-shared-execution.py --probe-fuzz` from VerifiedMark
`v0.2.2` to reproduce the cases with paired native sources. Under the
proposed rule, each varying one-run case fails at `parse`, both endpoint
failures are observable at `scenario` with two runs, and the singleton
remains valid. This makes the declared run count a bound on invocations.
Review the empty-collection case separately when an element-value endpoint
can only be observed at a nonempty length.

## Resource accounting in the Wasm profile

[Issue #57](https://github.com/bradwestness/verifiedmark/issues/57) reproduced
the same module paying startup fuel on a 16 KiB host and no startup fuel on
a 4 KiB host. The next Wasm profile should start the declared invocation fuel
budget after successful instantiation and reset it at each invocation.
Instantiation and initialization still need a finite host allowance. A
failure there is an infrastructure or budget diagnostic. It cannot satisfy a
modeled invocation failure or contribute to its reported fuel.

Use the same small module with a static data segment on both host page sizes.
At the same invocation fuel limit, require matching verdict and fuel
consumption, including one invocation exactly at its limit. Test exhausted
instantiation separately.

[Issue #58](https://github.com/bradwestness/verifiedmark/issues/58) covers
Terrane's limits on source parameters, branches, loop depth, and lines. The
portable Core rule is monotonic ceiling composition. Introduce a canonical
Wasm profile directive only where the profile can define a stable unit across
its source-to-artifact bindings. Terrane can enforce source complexity in
Terrane's own configuration. A fixture for each adopted directive should
exercise an equal child ceiling, a narrowed child ceiling, and a child
attempt to widen it.

## Evidence before adoption

Use one pair of implementations from two independent profiles with the same
portable expectations. A shared vector should record the expected verdict,
stage, and observations in both profiles. The adapter supplies native types
and host bindings.

| Draft case | Expected observations |
| --- | --- |
| HTTP retry with a fixture timeout followed by a success | One invocation sends two matching requests. A second invocation sends one. The latest invocation count is one and the scenario total is three. Advancing the clock preserves both values. |
| Modeled failure after a database write | The matching fault allows a later call to read the same host state. A second variant that evaluates a precondition failure cannot satisfy the expected fault. |
| Simulation with a captured result | A dispatch increments virtual state once. Two properties refer to one captured result and the next call observes the single increment. The first-seed replay repeats the same actions and observations. |
| Sequence with two implementations exporting `status` | Call the same named export on both participants and assert different values and stdout. Removing one used binding or making it ambiguous fails before dispatch. |
| Fuzz run count | Accept `int(7..=7)` at one run. For `int(6..=8)` at two runs, independently detect falsehood at 6 and at 8, with replay seed and input. The one-run varying case records the disagreement until the new rule is adopted. |

Keep `SPEC.md` as the source for shared sequencing, replay, and observations.
Profiles should document only their native virtual ports, fault mappings, and
runtime-specific steps. Exact assertion spellings and any AST changes can be
settled after the fixtures prove that the semantics work across profiles.
