# Roadmap

Forward-looking priorities for **VerifiedMark** in **Now / Next / Later** order.

## Now
- **Cross-implementation conformance tests:** Wire `conformance/valid/`, `conformance/invalid/`, and `conformance/profiles/` fixtures directly into Terrane and Floorplan CI pipelines so every verifier tests against the exact same Core and Profile corpus.
- **Additional canonical ecosystem profiles (`profiles/`):** Author `profiles/rust.md` (`*.rs.md`) and `profiles/typescript.md` (`*.ts.md`) to anchor a family of Floorplan-like verifiers across languages.

## Next
- **JSON Schema for VerifiedMark AST & Diagnostic Verdicts:** Publish machine-readable JSON Schemas (`schemas/verdict.schema.json`, `schemas/ast.schema.json`) so editors, CI bots, and MCP coding agents can validate verdicts uniformly across Profiles.
- **Reference Core parser & linter CLI (`verifiedmark`):** Lightweight pure-Rust CLI (`verifiedmark check`) that parses and lints any VerifiedMark Core `v0.1` document independently of target-runtime verifiers.

## Later
- **VerifiedMark `v1.0` stabilization:** Lock Core grammar, conformance test vectors, and Profile registry after real-world production experience across at least two independent runtimes.
- **Additional language Profiles:** Community Profiles for Rust (`*.rs.md`), TypeScript (`*.ts.md`), and Go (`*.go.md`).
