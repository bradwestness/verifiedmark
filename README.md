<p align="center">
  <img src="assets/seal.svg" alt="VerifiedMark — Crimson Wax Seal of Verification" width="176" />
</p>

<h1 align="center">VerifiedMark</h1>

<p align="center">
  <strong>Mechanically verifiable Markdown specifications for trustworthy Spec-Driven Development.</strong>
</p>

<p align="center">
  <a href="SPEC.md">Core Specification (v0.1)</a> ·
  <a href="EXTENSIONS.md">Profile &amp; Extension Guide</a> ·
  <a href="conformance/">Conformance Suite</a> ·
  <a href="ROADMAP.md">Roadmap</a>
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

## Example (VerifiedMark Core v0.1)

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

## Implementing Profiles

| Project | Profile ID | Spec Suffix | Conformance |
| :--- | :--- | :--- | :--- |
| **[Terrane](https://github.com/bradwestness/terrane)** | `terrane-wasm/0.1` | `*.trn.md` | Core v0.1 Level 2 + Wasm/Plates/WIT Profile |
| **[Floorplan](https://github.com/bradwestness/Floorplan)** | `floorplan-dotnet/0.1` | `*.cs.md` | Core v0.1 Level 1 + FSM + .NET/Roslyn Profile |

See [`EXTENSIONS.md`](./EXTENSIONS.md) to define a VerifiedMark Profile for another language or runtime.

---

## Validating the Conformance Corpus

```bash
python3 scripts/validate-conformance.py
```

## License

MIT — see [`LICENSE`](./LICENSE).
