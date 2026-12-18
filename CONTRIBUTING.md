# Contributing to VerifiedMark

Thank you for helping shape **VerifiedMark**, an open standard for mechanically verifiable Markdown specifications.

## Design Principles

1. **GitHub Flavored Markdown First:** Every VerifiedMark document MUST render cleanly on GitHub PRs and standard Markdown viewers without bespoke preprocessors.
2. **Core vs. Profile Discipline:** Only constructs that apply cleanly across multiple runtimes and languages belong in `SPEC.md` (Core). Runtime- or language-specific constructs belong in a canonical Profile under `profiles/` following `EXTENSIONS.md`.
3. **Anti-Cheat Soundness Is Non-Negotiable:** No specification change or profile extension may weaken contract overlay, monotonic permission ceilings, or closed-world verification guarantees.
4. **Strict Versioning & Immutable Published Schemas:** Follow [`VERSIONING.md`](./VERSIONING.md) and [`versions.json`](./versions.json). Never mutate a previously tagged `schemas/*.schema.json` file; bump the Core or Profile minor version (to `"status": "draft"`) for normative edits, or label purely editorial PRs with `editorial`.
5. **Conformance Vectors Alongside Normative Changes:** Every normative rule added to `SPEC.md` or `profiles/*.md` should include matching valid and invalid fixtures under `conformance/`.

## Pull Request Process

1. Create a semantically named branch off up-to-date `main` (`feat/<slug>`, `fix/<slug>`, `docs/<slug>`, `chore/<slug>`).
2. Classify your change per [`VERSIONING.md`](./VERSIONING.md) (`Editorial` vs `Normative Core` vs `Normative Profile`) and update `versions.json` + `CHANGELOG.md` accordingly.
3. Run the full local verification suite:
   ```bash
   python3 scripts/validate-conformance.py
   python3 scripts/check-version-policy.py
   PYTHONPATH=src python3 -m unittest discover -s tests -v
   ```
4. Open a Pull Request against `main` and wait for CI checks to pass before squash-merging.

## PyPI releases

After tagging a release as described in [VERSIONING.md](VERSIONING.md), run
the **Publish to PyPI** workflow from `main` with the existing release tag.
It builds and smoke-tests the distributions from that tag. Set `publish` to
`true` to upload them with the `pypi` environment's Trusted Publisher.
