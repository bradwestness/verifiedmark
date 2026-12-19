# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

> **Guiding principle — Dogfood every Profile:** New canonical language Profiles (`profiles/*.md`) are co-designed and validated alongside a real implementing verifier rather than authored purely on paper, ensuring Core and Profile ergonomics hold up against real compilers, type checkers, and test runners.

## Now
- **Coordinated `v0.3.0` reference releases:** All six canonical ecosystem profiles (`verifiedmark-wasm/0.3`, `verifiedmark-dotnet/0.3`, `verifiedmark-rust/0.3`, `verifiedmark-python/0.2`, `verifiedmark-go/0.2`, `verifiedmark-ts/0.2`) and `verifiedmark-core/0.3` / `verifiedmark-report/0.3` are frozen at `v0.3.0` with all six verifiers dogfooded against `--probe-03` and live `evidence[]` federation. Cut and smoke-test coordinated downstream `0.3` verifier releases in the [release readiness matrix](docs/Reference-Implementations.md).

## Next
- **Expanded multi-language executable federation:** Add shared executable `evidence[]` federation vectors pairing `wasm-to-python` and `wasm-to-go` alongside `wasm-to-typescript`, plus optional `coverage`/`mutation` completeness stages across remaining verifiers.
- **JavaScript / TypeScript profile (`verifiedmark-ts`):** Expand future profile revisions with [Portafilter](https://portafilter.westness.cc/) for React reducer and hook state machines, generated TypeScript diff hygiene, and scenario runs in Vitest and Deno.
- **Tool-scoped source metrics:** Keep Terrane's structural source-size and nesting limits documented as tool policy outside Core and `verifiedmark-wasm` while they depend on Terrane-specific metrics (`#58`).

## Later
- **Additional community Profiles:** Expand the canonical profile registry with additional ecosystems backed by conforming implementations, and evolve `verifiedmark-go` (`async`/`net` bindings) alongside [Storeypole](https://storeypole.westness.cc/).
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across multiple independent runtimes.
