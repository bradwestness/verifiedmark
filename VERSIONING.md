# VerifiedMark Versioning & Compatibility Policy

This document defines the normative versioning rules for the **VerifiedMark** Core specification, canonical ecosystem Profiles, JSON Schemas, conformance corpus, and reference Python CLI (`verifiedmark`).

All rules below are mechanically enforced by [`scripts/validate-conformance.py`](./scripts/validate-conformance.py) and [`scripts/check-version-policy.py`](./scripts/check-version-policy.py) on every Pull Request.

---

## 1. Independent Version Surfaces

VerifiedMark maintains **four distinct, explicitly tracked version surfaces** declared in [`versions.json`](./versions.json):

| Surface | Format | Examples | Scope |
| :--- | :--- | :--- | :--- |
| **Repository & Reference CLI Release** | `MAJOR.MINOR.PATCH` (SemVer) | `0.1.0`, `0.1.1`, `0.2.0` | Git release tags (`v0.1.0`), [`pyproject.toml`](./pyproject.toml), [`CHANGELOG.md`](./CHANGELOG.md) |
| **Core Specification ID** | `verifiedmark-core/<MAJOR>.<MINOR>` | `verifiedmark-core/0.1` | [`SPEC.md`](./SPEC.md) + `conformance/{valid,invalid}/` |
| **Canonical Profile ID** *(independent per ecosystem)* | `verifiedmark-<ecosystem>/<MAJOR>.<MINOR>` | `verifiedmark-wasm/0.1`, `verifiedmark-dotnet/0.1`, `verifiedmark-rust/0.1` | [`profiles/<ecosystem>.md`](./profiles/) + `conformance/profiles/<ecosystem>/` |
| **Machine Schema IDs** *(append-only once tagged)* | `verifiedmark-<kind>/<MAJOR>.<MINOR>` | `verifiedmark-ast/0.1`, `verifiedmark-report/0.1`, `verifiedmark-oracle-mcp/0.1` | [`schemas/*.schema.json`](./schemas/) published at `https://verifiedmark.westness.cc/schemas/` |

### Why Profiles and Schemas Version Independently

- **Profiles are decoupled from Core:** Adding a `.NET`-specific directive to [`profiles/dotnet.md`](./profiles/dotnet.md) bumps `verifiedmark-dotnet/0.1` → `verifiedmark-dotnet/0.2` without forcing `verifiedmark-core`, `verifiedmark-rust`, or `verifiedmark-wasm` to churn. Each profile explicitly pins its `Core Baseline` (`verifiedmark-core/<MAJOR>.<MINOR>`).
- **Schemas are immutable once published:** Published `$id` URLs under `https://verifiedmark.westness.cc/schemas/` are permanent contracts for downstream verifiers and CI reporters. Once a release tag (`vX.Y.Z`) ships a schema file (e.g., `schemas/ast.v0.1.schema.json`), that file **MUST NOT** be modified in place. Normative schema changes **MUST** add a new versioned file (e.g., `schemas/ast.v0.2.schema.json`) while keeping prior versions intact.

---

## 2. Draft vs. Frozen Lifecycle

Every specification surface in [`versions.json`](./versions.json) carries an explicit lifecycle status:

- **`"frozen"`:** Published and locked at a release tag (e.g., `v0.1.0`). No normative changes may land against a frozen version ID.
- **`"draft"`:** An open development cycle for the *next* minor or major version (for example, `verifiedmark-core/0.2` after `v0.1.0` is tagged). Multiple normative PRs may land in a `"draft"` cycle while downstream toolchains (Terrane, Floorplan, Plimsoll) dogfood the revision; cutting the next release tag (`v0.2.0`) flips `"draft"` back to `"frozen"`.

---

## 3. Classification Matrix — Editorial vs. Normative

Every Pull Request modifying specification, schema, or conformance files **MUST** be classified using this table:

| Change Kind | Examples | Required Version Action | PR Label |
| :--- | :--- | :--- | :--- |
| **Editorial / Patch** *(non-normative)* | Typo fixes, prose clarifications that do not alter what is accepted/rejected, site/wiki/README updates, parser bug fixes enforcing *already-normative* rules, or adding conformance fixtures covering *already-normative* rules. | Keep `MAJOR.MINOR` Spec/Profile/Schema IDs unchanged. Bump repository `PATCH` (`0.1.0` → `0.1.1`) when cutting a maintenance release. Update `CHANGELOG.md`. | `editorial` *(required if touching a frozen spec or fixture)* |
| **Normative Core Change** | Adding new Markdown syntax, directives, operators, scenario clauses, AST semantics, or tightening previously unspecified behavior into a MUST-reject rule in `SPEC.md`. | Bump `core.version` in `versions.json` (`0.1` → `0.2`, `status: "draft"`), update `SPEC.md` header & reference parser, add valid/invalid conformance fixtures, add new `schemas/*.v0.2.schema.json` if AST/report shape changed, and update `CHANGELOG.md`. | *(none required)* |
| **Normative Profile Change** | Adding profile-specific types, capabilities, directives, or verification rules to `profiles/<ecosystem>.md`. | Bump `profiles.<ecosystem>.version` in `versions.json` (`0.1` → `0.2`, `status: "draft"`), update `profiles/<ecosystem>.md`, add profile conformance fixtures, and update `CHANGELOG.md`. Core and other profiles remain unchanged. | *(none required)* |
| **New Canonical Profile** | Adding a new ecosystem profile (e.g., `profiles/typescript.md` at `verifiedmark-ts/0.1`). | Register the new profile in `versions.json`, add `profiles/<ecosystem>.md`, add conformance fixtures, and update `README.md`, `EXTENSIONS.md`, `site/index.html`, `docs/Home.md`, `docs/_Sidebar.md`, and `.github/workflows/publish-wiki.yml`. | *(none required)* |
| **Pre-1.0 vs. Post-1.0 Compatibility** | Before `v1.0.0`, minor bumps (`0.1` → `0.2`) may include additive or breaking spec revisions. Starting at `v1.0.0`, minor bumps (`1.0` → `1.1`) **MUST** be strictly backward-compatible and breaking changes **MUST** bump `MAJOR` (`2.0`). | Follow SemVer 2.0.0 strictly from `1.0.0` onward. | — |

---

## 4. Mechanical Enforcement in CI

This repository enforces the policy above automatically via two zero-dependency scripts run in [`.github/workflows/ci.yml`](./.github/workflows/ci.yml):

1. **`python3 scripts/validate-conformance.py`**
   - Verifies that `versions.json`, `SPEC.md`, `profiles/*.md`, `schemas/*.schema.json`, `pyproject.toml`, `src/verifiedmark/`, and `site/index.html` agree on every active version ID and release string.
   - Verifies **profile documentation parity**: every canonical profile registered in `versions.json` MUST be linked in `README.md`, `EXTENSIONS.md`, `site/index.html`, `docs/Home.md`, `docs/_Sidebar.md`, `conformance/README.md`, and `.github/workflows/publish-wiki.yml`.
2. **`python3 scripts/check-version-policy.py`**
   - Compares against the latest `v*` release tag and the Pull Request diff:
     - **Published Schema Immutability:** Fails unconditionally if any `schemas/*.schema.json` file that existed at the latest release tag is modified.
     - **Frozen Spec Guard:** Fails if a PR modifies `SPEC.md`, `profiles/<p>.md`, or their conformance fixtures while that surface's version in `versions.json` still matches the frozen version at the latest release tag—unless the PR explicitly carries the `editorial` label.
     - **Changelog Gate:** Fails if a PR modifies `SPEC.md`, `profiles/*.md`, `schemas/`, `conformance/`, or `src/verifiedmark/` without updating `CHANGELOG.md`.

---

## 5. Cutting a Release Tag

When freezing a draft cycle into a release (e.g., `v0.1.0` or `v0.2.0`):

1. Set `status` to `"frozen"` for every released surface in [`versions.json`](./versions.json) and update `release` (and [`pyproject.toml`](./pyproject.toml) / [`src/verifiedmark/__init__.py`](./src/verifiedmark/__init__.py)).
2. Update `Status:` headers in `SPEC.md`, `EXTENSIONS.md`, `ORACLE.md`, `profiles/*.md`, and `site/index.html` from `Working Draft` to `Release`.
3. Move `## [Unreleased]` entries in [`CHANGELOG.md`](./CHANGELOG.md) under `## [X.Y.Z] - YYYY-MM-DD`.
4. Merge the release-prep PR into `main`, verify CI passes, and push an annotated SemVer tag on `main`:
   ```bash
   git tag -a vX.Y.Z -m "VerifiedMark vX.Y.Z"
   git push origin vX.Y.Z
   ```
5. Downstream verifiers (Terrane, Floorplan, Plimsoll) should pin and test against the tagged conformance corpus (`vX.Y.Z`).
