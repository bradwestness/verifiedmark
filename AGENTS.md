# AGENTS.md — VerifiedMark

Guidance for AI agents and contributors working in this repository.

## Project Overview

**VerifiedMark** is the canonical open specification for **mechanically verifiable Markdown specifications**—designed for trustworthy Spec-Driven Development (SDD) where humans author and review Markdown boundaries while static checkers, SMT solvers (e.g., Z3), and deterministic runners verify implementations automatically.

## Repository Layout

- `SPEC.md` — Normative **VerifiedMark Core** specification (language- and runtime-agnostic).
- `EXTENSIONS.md` — Normative **Profile & Extension Framework** defining how language/runtime profiles (such as WebAssembly `*.trn.v.md`, .NET `*.cs.v.md`, Rust `*.rs.v.md`, and Python `*.py.v.md`) extend Core without breaking soundness invariants.
- `ORACLE.md` — Normative machine verification report contract (`verify-report`) and optional MCP agent oracle conventions.
- `VERSIONING.md` & `versions.json` — Normative versioning & compatibility policy and single-source-of-truth version manifest for Core, Profiles, JSON Schemas, and releases.
- `profiles/` — Canonical, tool-agnostic ecosystem profiles (`wasm.md`, `dotnet.md`, `rust.md`, `python.md`).
- `schemas/` — Published Draft 2020-12 JSON Schemas (`ast`, `verify-report`, `oracle-mcp`). **Strictly append-only once tagged.**
- `src/verifiedmark/` — Zero-dependency pure-stdlib Python reference Core parser, conformance linter, and report validator.
- `conformance/valid/`, `conformance/invalid/`, `conformance/profiles/`, `conformance/reports/` — Portable conformance fixture corpus.
- `scripts/validate-conformance.py` — Zero-dependency validator verifying conformance fixtures, JSON schemas, version manifest sync, and profile doc parity.
- `scripts/check-version-policy.py` — CI gate enforcing frozen-spec versioning rules, published schema immutability, and `CHANGELOG.md` updates.
- `docs/` & `site/` — GitHub Wiki sources and static whitepaper site (`https://verifiedmark.westness.cc/`).
- `assets/seal.svg` — Official VerifiedMark "Seal of Proof" emblem.

## Engineering Invariants

1. **Keep Core runtime-agnostic:** Never leak WebAssembly-specific (`Wasm size`, `Fuel`, `.wit`), .NET-specific (`decimal`, Roslyn attributes, `*.g.cs`), or Rust-specific (`no_std`, `unsafe`, `Cargo.toml`) concepts into `SPEC.md`. Those belong in canonical Profile documents under `profiles/`.
2. **Preserve anti-cheat & monotonic invariants:** Every profile MUST uphold the non-negotiable soundness rules defined in `EXTENSIONS.md`.
3. **Strict spec, profile, and schema versioning (`VERSIONING.md`):**
   - Check `versions.json` before modifying `SPEC.md`, `profiles/*.md`, `schemas/*.schema.json`, or `conformance/`.
   - **Never mutate a previously tagged `schemas/*.schema.json` file in place.** Any normative schema change MUST add a new versioned schema file (e.g., `ast.v0.2.schema.json`) and update `versions.json`.
   - **Never land normative edits against a `"frozen"` Core or Profile version.** Either bump the touched surface's minor version (`0.1` → `0.2` with `"status": "draft"`) in `versions.json` (plus headers and parser constants), or apply the `editorial` PR label strictly for non-normative clarifications/fixes.
   - Always update `CHANGELOG.md` for any change to specs, profiles, schemas, fixtures, or `src/verifiedmark/`.
4. **Keep profiles synced across docs & site:** Whenever adding or updating a canonical profile in `profiles/` and `versions.json`, update `README.md`, `EXTENSIONS.md`, `site/index.html`, `docs/Home.md`, `docs/_Sidebar.md`, `conformance/README.md`, and `.github/workflows/publish-wiki.yml` in the same PR.
5. **Conformance-first changes:** Any normative grammar or rule change in `SPEC.md` or `profiles/*.md` MUST include valid/invalid fixtures under `conformance/` and pass all local verification commands.
6. **Branch & PR workflow:** Never push directly to protected `main`; land changes via short-lived semantic branches (`feat/<slug>`, `fix/<slug>`, `docs/<slug>`, `chore/<slug>`) and squash-merged PRs after CI passes.

## Verification Commands

```bash
python3 scripts/validate-conformance.py
python3 scripts/check-version-policy.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
