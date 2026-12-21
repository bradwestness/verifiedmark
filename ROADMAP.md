# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

> **Guiding principle — Dogfood every Profile:** New canonical language Profiles (`profiles/*.md`) are co-designed and validated alongside a real implementing verifier rather than authored purely on paper, ensuring Core and Profile ergonomics hold up against real compilers, type checkers, and test runners.

## Now
- **Core `0.4` draft & ecosystem rollout (`v0.4.0`):** Dogfood `verifiedmark-core/0.4` (`proc` capability `#94`, `stdin`/`stderr` stdio fixtures `#93`, `#### Case` `returns.<field>` / `after <param>` assertions `#95`, `#### Scenario` `proc` / `fs dir` / inbound `http request`/`http response` fixtures `#96`, and strict `## Invariants` / `## Expect Failure` stage validation `#97`) across all six implementing verifiers (`Terrane`, `Floorplan`, `Plimsoll`, `Antivenin`, `Storeypole`, `Portafilter`) using `--probe-04` and freeze `v0.4.0`.

## Next
- **Expanded multi-language executable federation:** Add shared executable `evidence[]` federation vectors pairing `wasm-to-python` and `wasm-to-go` alongside `wasm-to-typescript`, plus optional `coverage`/`mutation` completeness stages across remaining verifiers.
- **JavaScript / TypeScript profile (`verifiedmark-ts`):** Expand future profile revisions with [Portafilter](https://portafilter.westness.cc/) for React reducer and hook state machines, generated TypeScript diff hygiene, and scenario runs in Vitest and Deno.
- **Tool-scoped source metrics:** Keep Terrane's structural source-size and nesting limits documented as tool policy outside Core and `verifiedmark-wasm` while they depend on Terrane-specific metrics (`#58`).

## Later
- **Additional community Profiles:** Expand the canonical profile registry with additional ecosystems backed by conforming implementations, and evolve `verifiedmark-go` (`async`/`net` bindings) alongside [Storeypole](https://storeypole.westness.cc/).
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across multiple independent runtimes.
