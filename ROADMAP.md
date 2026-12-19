# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

> **Guiding principle — Dogfood every Profile:** New canonical language Profiles (`profiles/*.md`) are co-designed and validated alongside a real implementing verifier rather than authored purely on paper, ensuring Core and Profile ergonomics hold up against real compilers, type checkers, and test runners.

## Now
- **Reference implementation releases:** Use the [release readiness baseline](docs/Reference-Implementations.md) to track a full reference verifier for each profile. Pin the shared structural and report corpus in CI, and add paired executable fixtures for the mandatory Core gates and each profile's native rules.

## Next
- **Foreign verification evidence:** Review [one Core and report proposal](proposals/federation-evidence.md) for binding artifact identity and effective policy to a foreign import.
- **Deterministic execution:** Review the [invocation and observation proposal](proposals/deterministic-execution.md) across scenarios, simulations, and sequences, with shared executable vectors for two profiles.
- **JavaScript / TypeScript profile:** Refine the draft `verifiedmark-ts/0.1` with [Portafilter](https://portafilter.westness.cc/) and its `*.js.v.md` and `*.ts.v.md` fixtures. Follow-up work includes React reducer and hook state machines, `## Bindings`, capability confinement, generated TypeScript diff hygiene, and scenario runs in Vitest and Deno.
- **WebAssembly fuel metering:** Define an invocation-scoped fuel budget in the next Wasm profile draft and exercise it across host page sizes. Keep Terrane's structural source limits documented as tool policy while they use Terrane-specific metrics. [Fuel boundary (#57)](https://github.com/bradwestness/verifiedmark/issues/57) · [Source metrics (#58)](https://github.com/bradwestness/verifiedmark/issues/58)

## Later
- **Additional community Profiles:** Expand the canonical profile registry with additional ecosystems backed by conforming implementations. Exercise the [draft Go profile](profiles/go.md) using the shared vectors and [Storeypole](https://storeypole.westness.cc/).
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across multiple independent runtimes.
