# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

> **Guiding principle — Dogfood every Profile:** New canonical language Profiles (`profiles/*.md`) are co-designed and validated alongside a real implementing verifier rather than authored purely on paper, ensuring Core and Profile ergonomics hold up against real compilers, type checkers, and test runners.

## Now
- **Reference implementation releases:** Use the [release readiness baseline](docs/Reference-Implementations.md) to track a full reference verifier for each profile. Pin the shared structural and report corpus in CI, and add paired executable fixtures for the mandatory Core gates and each profile's native rules.

## Next
- **JavaScript / TypeScript profile:** Refine the draft `verifiedmark-ts/0.1` with [Portafilter](https://portafilter.westness.cc/) and its `*.js.v.md` and `*.ts.v.md` fixtures. Follow-up work includes React reducer and hook state machines, `## Bindings`, capability confinement, generated TypeScript diff hygiene, and scenario runs in Vitest and Deno.

## Later
- **Additional community Profiles:** Expand the canonical profile registry with additional ecosystems backed by conforming implementations. [Storeypole](https://storeypole.westness.cc/) provides a draft Go profile and `*.go.v.md` fixtures to inform a canonical Go profile.
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across multiple independent runtimes.
