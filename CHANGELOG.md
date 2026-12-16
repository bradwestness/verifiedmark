# Changelog

All notable changes to the VerifiedMark specification and conformance corpus will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0/).

## [Unreleased]

### Added
- **Multi-Step Stateful Scenarios, Outbound HTTP Assertions & Single-Quoted Strings:** Extended `SPEC.md` (Section 8.1 and 8.3) and `conformance/valid/06_stateful_scenarios.md` with single-quoted UTF-8 string literals (`'{"id":"ord1"}'` requiring no `\"` escapes for JSON/HTML), multi-step `When` / `Then` chains sharing a single virtual host transaction inside `#### Scenario:`, and outbound HTTP call assertions (`http METHOD "url" was called`, `was called with <bytes>`, and `was not called`).
- **Stateful Host Scenarios (`#### Scenario:`) & Spec-Only Interfaces / Compile-Time DI (`## Interface` & `## Bindings`):** Added declarative virtual-host setup/post-state scenarios (`Given db/fs/http/seed`, `When fn(...)`, `Then returns/stdout/db/fs`) and contract-only `## Interface` specs wired via manifest `## Bindings` (with behavioral subtyping proofs) to `SPEC.md` (Core Level 2), `Then status == <code>` to `profiles/wasm.md`, and matching valid/invalid conformance fixtures.
- **Academic Whitepaper Site (`https://verifiedmark.westness.cc/`) & Automated GitHub Wiki Sync:** Added a stationery and crimson wax-seal academic whitepaper site (`site/index.html`, `site/styles.css`, `site/robots.txt`, `site/sitemap.xml`) deployed via `.github/workflows/publish-docs.yml` (custom domain `CNAME: verifiedmark.westness.cc`) alongside single-source GitHub Wiki publishing (`docs/`, `.github/workflows/publish-wiki.yml`).
- **Canonical Ecosystem Profiles (`profiles/wasm.md`, `profiles/dotnet.md`):** Added tool-agnostic canonical language/runtime profiles (`verifiedmark-wasm/0.1` and `verifiedmark-dotnet/0.1`) with profile conformance fixtures under `conformance/profiles/{wasm,dotnet}/` and updated `EXTENSIONS.md` to separate canonical ecosystem profiles from tool-specific implementation guides.
- **VerifiedMark Core v0.1 (`SPEC.md`):** Initial normative RFC 2119 specification unifying shared constructs across Terrane (`*.trn.md`) and Floorplan (`*.cs.md`), including Core Level 1 and Level 2 conformance tiers, `## Permissions`, `## Limits` (`Overflow: checked | unbounded`), `## Constants`, `## Invariants`, `## Behavior` (`Given`/`When`/`Returns` + expression precedence & built-ins), inline GFM example tables, `#### Case` + `@file`, `#### Fuzz`, `#### Simulate`, executable Mermaid diagrams (`#### State Machine` + `## State Machine` / `## States`, `## Sequence`, `## Topology`), `## Tests` + `## Expect Failure`, and the diagnostic/witness JSON contract.
- **Profile & Extension Framework (`EXTENSIONS.md`):** Formalized profile identifiers, `*.<ext>.md` file discovery, the 5 permitted extension points, and the 6 non-negotiable Core soundness invariants.
- **Conformance Suite (`conformance/` & `scripts/validate-conformance.py`):** Added initial valid and invalid VerifiedMark Core v0.1 fixtures plus zero-dependency CI validation.
- **Brand Asset (`assets/seal.svg`):** Added the crimson wax seal VerifiedMark emblem.
