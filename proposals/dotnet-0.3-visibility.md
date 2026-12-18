# .NET profile 0.3 draft: state-machine bindings and public methods

**Proposed profile** `verifiedmark-dotnet/0.3`  
**Core baseline** `verifiedmark-core/0.2`  
**Status** Draft for implementation review

## Public boundary

Core §6 defines the public contract in `## Behavior`. A top-level state
machine's `- Verify:` selects the C# method that implements its transitions.
An explicitly bound transition may be private. The verifier MUST check the
selected method against the diagram, including checks that reject transitions
the diagram omits.

A spec-bound type that exposes a transition or any other operation to verified
callers across modules MUST declare the corresponding callable signature in
`## Behavior`. The declaration and the state machine may refer to the same C#
method. Check the native signature, including overload selection, and treat
the definition and implementation of a C# partial method as a single method.
A public method on a behavior type is an export even when it has no
caller in the workspace. An undeclared export fails at `export` after
its earlier gates pass. The verifier MUST enforce the public contract for
same-assembly calls across verified modules.

A permission-only shell may constrain host capabilities for application code.
Verified consumers need a declared and checked behavior contract before
assuming a shell operation's guarantees. A failed export prevents dependent
verification from relying on that operation, including within the same C#
project.

## Executable acceptance cases

Start with the paired [Signal fixture](fixtures/dotnet-0.3-visibility) and use
the verifier's public entry point. Apply one variant at a time. Verify the
report with the frozen Core 0.2 report validator.

| Fixture or change | Required verifier result |
| --- | --- |
| Run the paired fixture as written | `ok` with one verified state machine. The public API is `Ready`. |
| Change `CanAdvance` to `public` | `export`, identifying `CanAdvance` as missing from `## Behavior`. |
| Change `CanAdvance` to `public` and declare `CanAdvance(from: SignalColor, to: SignalColor) -> bool` in `## Behavior` | `ok` with one verified state machine and both public methods declared. |
| Add a same-project verified consumer of the unlisted public `CanAdvance` variant | The producer fails at `export`. The consumer cannot prove or execute a case by relying on that operation. |
| Add an ambient clock read to the pure producer in the unlisted public variant | `capabilities` before `export`. |
| Split a declared public method into C# partial declaration and implementation | The verifier binds the one method and checks its implementation. |

Floorplan 0.5.2 verifies all three visibility variants. The isolated
implementation candidate verifies the private and declared-public variants
and rejects the unlisted public method at `export`. Same-project dependency
propagation and migration of the existing overload and automaton suites
still need implementation evidence. An additional fixture puts an unrelated public
method on the spec-bound type. The shared gate runner creates that fixture
from the existing boundary pair.
[Shared gate probes](https://github.com/bradwestness/verifiedmark/tree/v0.2.3/conformance#shared-execution)
