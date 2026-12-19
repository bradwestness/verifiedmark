<p align="center">
  <img src="assets/seal.svg" alt="VerifiedMark — Crimson Wax Seal of Verification" width="176" />
</p>

<h1 align="center">VerifiedMark</h1>

<p align="center">
  <strong>Mechanically verifiable Markdown specifications for trustworthy Spec-Driven Development.</strong>
</p>

<p align="center">
  <a href="https://verifiedmark.westness.cc/">Whitepaper</a> ·
  <a href="SPEC.md">Core Specification (v0.3 draft)</a> ·
  <a href="EXTENSIONS.md">Extension Guide</a> ·
  <a href="ORACLE.md">Oracle &amp; JSON Schema</a> ·
  <a href="VERSIONING.md">Versioning</a> ·
  <a href="https://github.com/bradwestness/verifiedmark/wiki">Wiki</a> ·
  <a href="conformance/">Conformance Suite</a>
</p>

---

## Why VerifiedMark?

Modern AI-assisted Spec-Driven Development (SDD) tools let humans write requirements in Markdown before an agent writes code—but those specs remain **non-binding prose**. Once the implementation drifts, the Markdown quietly goes stale and humans are pushed back into auditing thousands of lines of agent-generated diffs.

**VerifiedMark** turns plain GitHub Flavored Markdown into a **mechanically enforced boundary**:

- **Zero ambient authority (`## Permissions`):** Declare allowed capabilities (`Only: pure`, `alloc`, `io`, `fs`, `http`, `db`, `net`) enforced statically across every function and dependency.
- **Anti-cheat formal contracts (`Given` / `When` / `Returns` & `## Invariants`):** Write readable behavioral contracts and struct invariants that an SMT theorem prover (such as Z3) proves across *all* inputs—overlaying the spec directly onto the implementation so agents can never cheat by weakening assertions.
- **Closed-world executable diagrams:** Standard GitHub-rendered Mermaid `stateDiagram-v2`, `sequenceDiagram`, and `flowchart` blocks are verified exhaustively against the implementation.
- **Concrete examples, fuzzing & chaos simulation:** Inline GFM tables, `#### Fuzz` properties, `#### Simulate` multi-seed sweeps, and `## Expect Failure` negative test suites live right beside the contracts.
- **Core + Profiles:** One language-agnostic **Core Specification** (`SPEC.md`), extended cleanly by runtime-specific **Profiles** (`EXTENSIONS.md`) without breaking trustworthiness invariants.

---

## Example (VerifiedMark Core v0.3 Draft)

````markdown
# Orders/RefundRules

Determines whether an order refund is permitted within captured funds.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Behavior

### `can_refund(amount_cents: int, captured_cents: int, refunded_cents: int) -> bool`

Returns `true` if and only if `amount_cents` is positive and fits within the remaining unrefunded balance.

- Given `0 <= refunded_cents <= captured_cents`
- When `amount_cents <= 0`, returns `result == false`
- Returns `result == (amount_cents > 0 and amount_cents <= captured_cents - refunded_cents)`

| amount_cents | captured_cents | refunded_cents | returns |
| --- | --- | --- | --- |
| 500 | 1000 | 0 | true |
| 1500 | 1000 | 0 | false |
| 0 | 1000 | 0 | false |
````

Every line renders natively on GitHub PRs while giving a conforming verifier everything it needs to prove bounds, checked overflow, capability isolation, and concrete examples automatically.

---

## Canonical Profiles & Implementing Tools

Canonical language/runtime profiles live in [`profiles/`](./profiles/) so any family of verifiers in an ecosystem shares one portable spec format, while each tool documents its own CLI, analyzers, and caches in its own repo:

| Ecosystem Profile | Profile ID | Spec Suffix | Implementing Tool(s) |
| :--- | :--- | :--- | :--- |
| **[WebAssembly Profile](./profiles/wasm.md)** | `verifiedmark-wasm/0.3` *(draft)* | `*.wasm.v.md` / `*.trn.v.md` | **[Terrane](https://github.com/bradwestness/terrane)** |
| **[.NET / C# Profile](./profiles/dotnet.md)** | `verifiedmark-dotnet/0.3` *(draft)* | `*.cs.v.md` | **[Floorplan](https://github.com/bradwestness/Floorplan)** |
| **[Rust Profile](./profiles/rust.md)** | `verifiedmark-rust/0.3` *(draft)* | `*.rs.v.md` | **[Plimsoll](https://github.com/bradwestness/plimsoll)** |
| **[Python Profile](./profiles/python.md)** | `verifiedmark-python/0.2` *(draft)* | `*.py.v.md` | **[Antivenin](https://github.com/bradwestness/antivenin)** |
| **[Go Profile](./profiles/go.md)** | `verifiedmark-go/0.2` *(draft)* | `*.go.v.md` | **[Storeypole](https://github.com/bradwestness/storeypole)** |
| **[TypeScript Profile](./profiles/typescript.md)** | `verifiedmark-ts/0.2` *(draft)* | `*.ts.v.md` / `*.js.v.md` | **[Portafilter](https://github.com/bradwestness/portafilter)** |

Antivenin verifies contracts and runs examples for ordinary Python modules. See its [Core 0.2 conformance audit](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md) and [Django Polls case study](https://github.com/bradwestness/antivenin/blob/main/docs/Django-Polls.md).

Storeypole pairs ordinary Go code with Markdown specifications and generates native Go tests. See its [Go profile](./profiles/go.md) and [conformance status](https://github.com/bradwestness/storeypole/blob/main/CONFORMANCE.md).

[Portafilter](https://portafilter.westness.cc/) checks `*.js.v.md` and `*.ts.v.md` files. See the [TypeScript profile](./profiles/typescript.md) and [Core conformance status](https://github.com/bradwestness/portafilter/blob/main/docs/core-conformance.md).

See [`EXTENSIONS.md`](./EXTENSIONS.md) to author a new ecosystem profile or register a conforming tool, and [`VERSIONING.md`](./VERSIONING.md) for spec, profile, and schema versioning rules.

The [reference release matrix](./docs/Reference-Implementations.md) records the installed verifier releases, exact fixture pins, and coverage. The [v0.2.4 corpus](https://github.com/bradwestness/verifiedmark/tree/v0.2.4/conformance#shared-execution) contains the shared proof, execution, and report checks.

---

## Reference Core Parser, CLI & Conformance Corpus

The zero-dependency reference parser, conformance linter, and report validator
are available on [PyPI](https://pypi.org/project/verifiedmark/).

```bash
uvx verifiedmark check path/to/specs
```

The [shared execution corpus](./conformance/README.md#shared-execution) runs
paired implementations and validates reports from the six verifier CLIs.

To run the reference implementation against the fixtures in this checkout:

```bash
# Lint specifications (auto-detects profile from *.ext.v.md, ignores README.md)
PYTHONPATH=src python3 -m verifiedmark check conformance/valid conformance/profiles --json

# Parse a specification into canonical verifiedmark-ast/0.3 JSON
PYTHONPATH=src python3 -m verifiedmark parse conformance/valid/02_invariants_and_fuzz.v.md

# Validate a CLI/MCP verification report against verifiedmark-report/0.2 or 0.3
PYTHONPATH=src python3 -m verifiedmark validate-report conformance/reports/valid_counterexample.json

# Run the full conformance validator & unit test suite
python3 scripts/validate-conformance.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT — see [`LICENSE`](./LICENSE).
