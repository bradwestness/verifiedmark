# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

> **Guiding principle — Dogfood every Profile:** New canonical language Profiles (`profiles/*.md`) are co-designed and validated alongside a real implementing verifier rather than authored purely on paper, ensuring Core and Profile ergonomics hold up against real compilers, type checkers, and test runners.

## Now
- **Holistic `0.3` Working Draft (`verifiedmark-core/0.3`, `verifiedmark-report/0.3`, `verifiedmark-wasm/0.3`, `verifiedmark-dotnet/0.3`):** Stabilize the draft additions for structured cross-profile federation evidence (`#42`, `#50`), deterministic execution & observation (`#43`, `#45`, `#67`, `#68`, `#70`), invocation-only Wasm fuel metering (`#57`), and `.NET` spec-driven visibility while preserving the frozen `v0.2.4` baseline for released verifiers.
- **Reference implementation releases:** Track the six released verifiers in the [release readiness matrix](docs/Reference-Implementations.md) and close remaining optional/partial coverage items before cutting `0.3` adoption releases.

## Next
- **Downstream `0.3` adoption & executable corpus:** Add shared executable vectors exercising `verifiedmark-report/0.3` `evidence[]`, `let` simulation bindings, scoped HTTP request counts, `fails with`, and multi-receiver Mermaid sequence participants across at least two independent verifiers before freezing `0.3`.
- **JavaScript / TypeScript profile (`verifiedmark-ts`):** Expand future profile revisions with [Portafilter](https://portafilter.westness.cc/) for React reducer and hook state machines, mutable record invariants, generated TypeScript diff hygiene, and scenario runs in Vitest and Deno.
- **Tool-scoped source metrics:** Keep Terrane's structural source-size and nesting limits documented as tool policy outside Core and `verifiedmark-wasm` while they depend on Terrane-specific metrics (`#58`).

## Later
- **Additional community Profiles:** Expand the canonical profile registry with additional ecosystems backed by conforming implementations, and evolve `verifiedmark-go` (`async`/`net` bindings) alongside [Storeypole](https://storeypole.westness.cc/).
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across multiple independent runtimes.
