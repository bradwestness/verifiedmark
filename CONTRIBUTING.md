# Contributing to VerifiedMark

Thank you for helping shape **VerifiedMark**, an open standard for mechanically verifiable Markdown specifications.

## Design Principles

1. **GitHub Flavored Markdown First:** Every VerifiedMark document MUST render cleanly on GitHub PRs and standard Markdown viewers without bespoke preprocessors.
2. **Core vs. Profile Discipline:** Only constructs that apply cleanly across multiple runtimes and languages belong in `SPEC.md` (Core). Runtime- or language-specific constructs belong in a Profile extension following `EXTENSIONS.md`.
3. **Anti-Cheat Soundness Is Non-Negotiable:** No specification change or profile extension may weaken contract overlay, monotonic permission ceilings, or closed-world verification guarantees.
4. **Conformance Vectors Alongside Normative Changes:** Every normative rule added to `SPEC.md` should include at least one valid and one invalid fixture under `conformance/`.

## Pull Request Process

1. Create a semantically named branch off up-to-date `main` (`feat/<slug>`, `fix/<slug>`, `docs/<slug>`, `chore/<slug>`).
2. Run the local verification suite:
   ```bash
   python3 scripts/validate-conformance.py
   ```
3. Update `CHANGELOG.md` under `## [Unreleased]` for any normative or fixture changes.
4. Open a Pull Request against `main` and wait for CI checks to pass before squash-merging.
