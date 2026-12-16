# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

> **Guiding principle — Dogfood every Profile:** New canonical language Profiles (`profiles/*.md`) are co-designed and validated alongside a real implementing verifier rather than authored purely on paper, ensuring Core and Profile ergonomics hold up against real compilers, type checkers, and test runners.

## Now
- **Cross-implementation conformance & oracle alignment:** Wire `conformance/` fixtures directly into Terrane CI (Floorplan already tests all 15 Core fixtures in CI) and align Terrane and Floorplan `--json` / MCP outputs to `schemas/verify-report.v0.1.schema.json` and `ORACLE.md`.
- **Publish `verifiedmark` to PyPI:** Ship automated OIDC PyPI releases for the pure-stdlib Python reference parser & CLI (`uvx verifiedmark check` / `pipx install verifiedmark`) so CI workflows can lint VerifiedMark specs in one line.

## Next
- **Rust Profile & Reference Verifier (`profiles/rust.md`, `*.rs.v.md`):** Co-design `verifiedmark-rust/0.1` alongside a real `cargo`-integrated verifier enforcing capability confinement (`Only: pure` without `unsafe`, ambient I/O, or mutable globals), Z3 contract/FSM proofs, and `cargo test` scenario/example execution, dogfooded on real Rust codebases.
- **TypeScript / React Profile & Reference Verifier (`profiles/typescript.md`, `*.ts.v.md` / `*.tsx.v.md`):** Co-design `verifiedmark-ts/0.1` alongside a real TypeScript & React verifier covering pure domain modules, React reducer/hook `stateDiagram-v2` state machines, DI `## Bindings`, AST capability confinement, Z3 proofs, `*.g.ts`/`*.g.tsx` PR diff hygiene, and Vitest/Deno scenario runs.

## Later
- **Python Profile & Reference Verifier (`profiles/python.md`, `*.py.v.md`):** Co-design `verifiedmark-python/0.1` alongside a verifier targeting a strictly typed static Python subset (`pyright`/`mypy` + AST capability allowlist forbidding dynamic imports/reflection), Z3 contract verification, and `pytest`/`hypothesis` scenario & property execution.
- **Additional community Profiles:** Expand the canonical profile registry with additional ecosystems (e.g., Go `*.go.v.md`) backed by conforming implementations.
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across multiple independent runtimes.
