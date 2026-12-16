# AGENTS.md — VerifiedMark

Guidance for AI agents and contributors working in this repository.

## Project Overview

**VerifiedMark** is the canonical open specification for **mechanically verifiable Markdown specifications**—designed for trustworthy Spec-Driven Development (SDD) where humans author and review Markdown boundaries while static checkers, SMT solvers (e.g., Z3), and deterministic runners verify implementations automatically.

## Repository Layout

- `SPEC.md` — Normative **VerifiedMark Core v0.1** specification (language- and runtime-agnostic).
- `EXTENSIONS.md` — Normative **Profile & Extension Framework** defining how language/runtime profiles (such as Terrane `*.trn.v.md` and Floorplan `*.cs.v.md`) extend Core without breaking soundness invariants.
- `conformance/valid/` — Valid VerifiedMark Core specification fixtures.
- `conformance/invalid/` — Invalid fixtures that conforming parsers MUST reject (with expected failure metadata).
- `scripts/validate-conformance.py` — Zero-dependency validator verifying conformance fixture syntax, heading rules, cross-links, and script file-size limits.
- `assets/seal.svg` — Official VerifiedMark "Seal of Proof" emblem.

## Engineering Invariants

1. **Keep Core runtime-agnostic:** Never leak WebAssembly-specific (`Wasm size`, `Fuel`, `.wit`) or .NET-specific (`decimal`, Roslyn attributes, `*.g.cs`) concepts into `SPEC.md`. Those belong in Profile documents hosted by their respective projects (and referenced in `README.md` / `EXTENSIONS.md`).
2. **Preserve anti-cheat & monotonic invariants:** Every profile MUST uphold the non-negotiable soundness rules defined in `EXTENSIONS.md`.
3. **Conformance-first changes:** Any grammar or rule change in `SPEC.md` must update `conformance/` and pass `python3 scripts/validate-conformance.py`.
4. **Branch & PR workflow:** Never push directly to protected `main` after initial bootstrap; land changes via short-lived semantic branches and squash-merged PRs after CI passes.

## Verification Command

```bash
python3 scripts/validate-conformance.py
```
