# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

> **Guiding principle — Dogfood every Profile:** New canonical language Profiles (`profiles/*.md`) are co-designed and validated alongside a real implementing verifier rather than authored purely on paper, ensuring Core and Profile ergonomics hold up against real compilers, type checkers, and test runners.

## Now
- **Cross-implementation conformance & oracle alignment:** Wire `conformance/` fixtures directly into Terrane CI (Floorplan and Plimsoll already test Core fixtures in CI) and align Terrane, Floorplan, and Plimsoll `--json` / MCP outputs to `schemas/verify-report.v0.2.schema.json` and `ORACLE.md`.
- **Python profile stabilization:** Refine `verifiedmark-python/0.1` through [Antivenin’s Django Polls case study](https://github.com/bradwestness/antivenin/blob/main/docs/Django-Polls.md) and the shared Python verdict fixtures.
- **Publish `verifiedmark` to PyPI:** Ship automated OIDC PyPI releases for the pure-stdlib Python reference parser & CLI (`uvx verifiedmark check` / `pipx install verifiedmark`) so CI workflows can lint VerifiedMark specs in one line.

## Next
- **JavaScript / TypeScript profile:** Refine the draft `verifiedmark-ts/0.1` with [Portafilter](https://portafilter.westness.cc/) and its `*.js.v.md` and `*.ts.v.md` fixtures. Follow-up work includes React reducer and hook state machines, `## Bindings`, capability confinement, generated TypeScript diff hygiene, and scenario runs in Vitest and Deno.

## Later
- **Additional community Profiles:** Expand the canonical profile registry with additional ecosystems backed by conforming implementations. [Storeypole](https://storeypole.westness.cc/) provides a draft Go profile and `*.go.v.md` fixtures to inform a canonical Go profile.
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across multiple independent runtimes.
