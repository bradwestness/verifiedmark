## Summary

<!-- Concise summary of what changed and why. -->

## Version Classification (`VERSIONING.md`)

- [ ] **Editorial / Non-normative** (apply `editorial` PR label if touching a frozen spec or fixture)
- [ ] **Normative Core change** (`versions.json` `core.version` bumped to next minor draft)
- [ ] **Normative Profile change** (`versions.json` `profiles.<name>.version` bumped to next minor draft)
- [ ] **New Canonical Profile** (added to `versions.json`, `profiles/`, `conformance/profiles/`, `README.md`, `EXTENSIONS.md`, `site/index.html`, `docs/`, and `publish-wiki.yml`)
- [ ] **Tooling / Site / Docs only** (no normative spec or schema changes)

## Verification

- [ ] `python3 scripts/validate-conformance.py` passes locally
- [ ] `python3 scripts/check-version-policy.py` passes locally
- [ ] `PYTHONPATH=src python3 -m unittest discover -s tests -v` passes locally
- [ ] Added or updated conformance fixtures under `conformance/` for normative changes
- [ ] Updated `CHANGELOG.md` (and `ROADMAP.md` if applicable)
