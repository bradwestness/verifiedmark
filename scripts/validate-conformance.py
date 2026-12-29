#!/usr/bin/env python3
"""Zero-dependency conformance, version-sync, and profile-parity validator."""

from __future__ import annotations

import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import verifiedmark  # noqa: E402
from verifiedmark.parser import PROFILE_IDS, infer_profile_from_path, parse_document  # noqa: E402
from verifiedmark.report import AST_SCHEMA_VERSION, REPORT_SCHEMA_VERSION, VALID_STAGES, validate_report  # noqa: E402

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
MINOR_VER_RE = re.compile(r"^\d+\.\d+$")
VALID_STATUSES = {"draft", "frozen"}
EXECUTABLE_PROFILES = {"go", "python", "typescript", "wasm"}


def check_svg(path: pathlib.Path) -> list[str]:
    try:
        ET.parse(path)
    except ET.ParseError as exc:
        return [f"{path.relative_to(ROOT)}: invalid SVG XML: {exc}"]
    return []


def check_schema_file(path: pathlib.Path) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{path.relative_to(ROOT)}: invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return [f"{path.relative_to(ROOT)}: schema root must be a JSON object"]
    errors: list[str] = []
    if data.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        errors.append(f"{path.relative_to(ROOT)}: missing or non-2020-12 $schema")
    schema_id = data.get("$id")
    expected_id = f"https://verifiedmark.westness.cc/schemas/{path.name}"
    if schema_id != expected_id:
        errors.append(f"{path.relative_to(ROOT)}: expected $id '{expected_id}', got '{schema_id}'")
    if not isinstance(data.get("title"), str) or not data["title"]:
        errors.append(f"{path.relative_to(ROOT)}: missing title")
    return errors


def _status_label(status: str, version: str) -> str:
    return f"Release `v{version}`" if status == "frozen" else f"Working Draft `v{version}`"


def check_versions_and_parity(root: pathlib.Path) -> tuple[dict, list[str]]:
    errors: list[str] = []
    manifest_path = root / "versions.json"
    if not manifest_path.is_file():
        return {}, ["missing required file: versions.json"]

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {}, [f"versions.json: invalid JSON: {exc}"]

    release = manifest.get("release", "")
    if not isinstance(release, str) or not SEMVER_RE.match(release):
        errors.append(f"versions.json: invalid SemVer release '{release}'")

    core = manifest.get("core", {})
    core_id = core.get("id", "")
    core_ver = core.get("version", "")
    core_status = core.get("status", "")
    if not MINOR_VER_RE.match(str(core_ver)) or core_id != f"verifiedmark-core/{core_ver}":
        errors.append(f"versions.json: inconsistent core id/version ({core_id!r} vs {core_ver!r})")
    if core_status not in VALID_STATUSES:
        errors.append(f"versions.json: invalid core.status '{core_status}'")

    # Sync SPEC.md
    spec_text = (root / "SPEC.md").read_text(encoding="utf-8")
    if f"**Identifier:** `{core_id}`" not in spec_text:
        errors.append(f"SPEC.md: missing '**Identifier:** `{core_id}`'")
    expected_core_status = _status_label(core_status, core_ver)
    if f"**Status:** {expected_core_status}" not in spec_text:
        errors.append(f"SPEC.md: missing '**Status:** {expected_core_status}'")

    # Sync pyproject.toml and Python package constants
    pyproject_text = (root / "pyproject.toml").read_text(encoding="utf-8")
    if f'version = "{release}"' not in pyproject_text:
        errors.append(f'pyproject.toml: expected version = "{release}"')
    if verifiedmark.__version__ != release:
        errors.append(f"src/verifiedmark/__init__.py: __version__ '{verifiedmark.__version__}' != '{release}'")
    if PROFILE_IDS.get("core") != core_id:
        errors.append(f"src/verifiedmark/parser.py: PROFILE_IDS['core'] '{PROFILE_IDS.get('core')}' != '{core_id}'")

    # Sync JSON schemas
    schemas = manifest.get("schemas", {})
    for key, info in schemas.items():
        sid = info.get("id", "")
        sver = info.get("version", "")
        sstatus = info.get("status", "")
        sfile = info.get("file", "")
        if not MINOR_VER_RE.match(str(sver)) or not sid.endswith(f"/{sver}"):
            errors.append(f"versions.json: schemas.{key} id/version mismatch ({sid!r} vs {sver!r})")
        if sstatus not in VALID_STATUSES:
            errors.append(f"versions.json: schemas.{key} invalid status '{sstatus}'")
        spath = root / sfile
        if not spath.is_file():
            errors.append(f"versions.json: schemas.{key} missing file '{sfile}'")
            continue
        if f".v{sver}.schema.json" not in spath.name:
            errors.append(f"{sfile}: filename does not match version 'v{sver}'")
        sdata = json.loads(spath.read_text(encoding="utf-8"))
        const_ver = sdata.get("properties", {}).get("schema_version", {}).get("const")
        if const_ver is not None and const_ver != sid:
            errors.append(f"{sfile}: schema_version const '{const_ver}' != '{sid}'")

    if schemas.get("ast", {}).get("id") != AST_SCHEMA_VERSION:
        errors.append(f"src/verifiedmark/report.py: AST_SCHEMA_VERSION '{AST_SCHEMA_VERSION}' != versions.json")
    if schemas.get("report", {}).get("id") != REPORT_SCHEMA_VERSION:
        errors.append(f"src/verifiedmark/report.py: REPORT_SCHEMA_VERSION '{REPORT_SCHEMA_VERSION}' != versions.json")

    # Sync site/views/**/*.trn.html
    site_views = sorted((root / "site/views").rglob("*.trn.html"))
    site_text = "\n".join(p.read_text(encoding="utf-8") for p in site_views)
    if f"VM-CORE-{core_ver}" not in site_text:
        errors.append(f"site/views: missing 'VM-CORE-{core_ver}'")
    if f"<code>{core_id}</code>" not in site_text:
        errors.append(f"site/views: missing '<code>{core_id}</code>'")
    site_status = f"Release v{core_ver}" if core_status == "frozen" else f"Working Draft v{core_ver}"
    if site_status not in site_text:
        errors.append(f"site/views: missing '{site_status}' in paper kicker")

    # Sync profiles & documentation parity
    readme_text = (root / "README.md").read_text(encoding="utf-8")
    ext_text = (root / "EXTENSIONS.md").read_text(encoding="utf-8")
    home_text = (root / "docs/Home.md").read_text(encoding="utf-8")
    sidebar_text = (root / "docs/_Sidebar.md").read_text(encoding="utf-8")
    conf_readme_text = (root / "conformance/README.md").read_text(encoding="utf-8")
    wiki_wf_text = (root / ".github/workflows/publish-wiki.yml").read_text(encoding="utf-8")

    profiles = manifest.get("profiles", {})
    for pname, info in profiles.items():
        pid = info.get("id", "")
        pver = info.get("version", "")
        pstatus = info.get("status", "")
        pbase = info.get("core_baseline", "")
        pspec = info.get("spec", "")
        psuffix = info.get("suffix", "")
        pwiki = info.get("wiki_page", "")
        ptools = info.get("tools", [])

        if not MINOR_VER_RE.match(str(pver)) or not pid.endswith(f"/{pver}"):
            errors.append(f"versions.json: profiles.{pname} id/version mismatch ({pid!r} vs {pver!r})")
        if pstatus not in VALID_STATUSES:
            errors.append(f"versions.json: profiles.{pname} invalid status '{pstatus}'")
        if not re.match(r"^verifiedmark-core/\d+\.\d+$", str(pbase)):
            errors.append(f"versions.json: profiles.{pname} invalid core_baseline '{pbase}'")
        else:
            pbase_ver = tuple(int(x) for x in pbase.split("/", 1)[1].split("."))
            core_ver_t = tuple(int(x) for x in str(core_ver).split("."))
            if pbase_ver > core_ver_t:
                errors.append(
                    f"versions.json: profiles.{pname} core_baseline '{pbase}' exceeds core '{core_id}'"
                )
        if PROFILE_IDS.get(pname) != pid:
            errors.append(f"src/verifiedmark/parser.py: PROFILE_IDS[{pname!r}] '{PROFILE_IDS.get(pname)}' != '{pid}'")

        pspec_path = root / pspec
        if not pspec_path.is_file():
            errors.append(f"versions.json: profiles.{pname} missing spec '{pspec}'")
        else:
            ptext = pspec_path.read_text(encoding="utf-8")
            if f"**Profile ID:** `{pid}`" not in ptext:
                errors.append(f"{pspec}: missing '**Profile ID:** `{pid}`'")
            expected_pstatus = _status_label(pstatus, pver)
            if f"**Status:** {expected_pstatus}" not in ptext:
                errors.append(f"{pspec}: missing '**Status:** {expected_pstatus}'")
            if f"`{pbase}`" not in ptext:
                errors.append(f"{pspec}: missing Core Baseline `{pbase}`")

        # Documentation & site parity across all canonical surfaces
        for doc_name, doc_text, tokens in (
            ("README.md", readme_text, [pid, pspec, *ptools]),
            ("EXTENSIONS.md", ext_text, [pid, pspec, *ptools]),
            ("site/views", site_text, [pid, pspec, *ptools]),
            ("docs/Home.md", home_text, [pid, pwiki, *ptools]),
            ("docs/_Sidebar.md", sidebar_text, [pwiki]),
            ("conformance/README.md", conf_readme_text, [psuffix]),
            (".github/workflows/publish-wiki.yml", wiki_wf_text, [pspec, f"{pwiki}.md", f"]({pwiki})"]),
        ):
            for tok in tokens:
                if tok not in doc_text:
                    errors.append(f"{doc_name}: missing reference '{tok}' for profile '{pname}'")

    # If all surfaces are frozen, CHANGELOG.md must contain a heading for this release
    all_frozen = (
        core_status == "frozen"
        and all(s.get("status") == "frozen" for s in schemas.values())
        and all(p.get("status") == "frozen" for p in profiles.values())
    )
    changelog_text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    if all_frozen and f"## [{release}]" not in changelog_text:
        errors.append(f"CHANGELOG.md: all surfaces are frozen at {release}, but '## [{release}]' heading is missing")

    return manifest, errors


def check_profile_verdicts(root: pathlib.Path, profile: str, info: dict) -> list[str]:
    path = root / f"{profile}-verdicts.json"
    verdicts = json.loads(path.read_text(encoding="utf-8"))
    failures: list[str] = []
    if (verdicts["profile"], verdicts["core"]) != (info["id"], info["core_baseline"]):
        failures.append(f"{path.name}: must target the declared profile and Core baseline")
    fixtures = {
        str(fixture.relative_to(root)): category == "profiles"
        for category in ("profiles", "profile-invalid")
        for fixture in (root / category / profile).glob("*.v.md")
    }
    if fixtures.keys() != verdicts["fixtures"].keys():
        failures.append(f"{path.name}: must name every {profile} profile fixture")
    for name, expected in verdicts["fixtures"].items():
        fixture = (root / name).resolve()
        if name not in fixtures or not fixture.is_relative_to(root) or not fixture.is_file():
            failures.append(f"{path.name}: missing or unsafe conformance vector {name!r}")
            continue
        if infer_profile_from_path(name) != profile:
            failures.append(f"{path.name}: {name!r} does not identify the {profile} profile")
            continue
        stage = expected["stage"]
        passed = fixtures[name]
        if expected["passed"] is not passed or (stage == "ok") != passed or stage not in VALID_STAGES | {"ok"}:
            failures.append(f"{path.name}: verdict disagrees with fixture category: {name}")
        if stage != "parse":
            if profile == "wasm":
                if not passed and not fixture.with_suffix("").with_suffix("").with_suffix(".trn").is_file():
                    failures.append(f"missing {profile} implementation for {name!r}")
            elif not fixture.with_suffix("").with_suffix("").is_file():
                failures.append(f"missing {profile} implementation for {name!r}")
        result = parse_document(fixture.read_text(encoding="utf-8"), spec_path=name, profile=profile)
        if result.passed != (stage != "parse"):
            failures.append(f"{profile} structural verdict differed from the fixture: {name}")
    return failures


def main() -> int:
    failures: list[str] = []

    for req in (
        "SPEC.md",
        "EXTENSIONS.md",
        "ORACLE.md",
        "VERSIONING.md",
        "versions.json",
        "README.md",
        "CHANGELOG.md",
        "ROADMAP.md",
        "LICENSE",
        "pyproject.toml",
        "assets/seal.svg",
        "docs/Home.md",
        "docs/_Sidebar.md",
        "site/_plate.trn.v.md",
        "site/main.trn.v.md",
        "site/client/_plate.trn.v.md",
        "site/client/main.trn.v.md",
        "site/views/layouts/base.trn.html",
        "site/views/index.trn.html",
        "site/views/sitemap.trn.xml",
        "site/styles.css",
    ):
        if not (ROOT / req).is_file():
            failures.append(f"missing required file: {req}")

    manifest, version_errors = check_versions_and_parity(ROOT)
    failures.extend(version_errors)

    failures.extend(check_svg(ROOT / "assets/seal.svg"))
    for schema_path in sorted((ROOT / "schemas").glob("*.schema.json")):
        failures.extend(check_schema_file(schema_path))

    valid_reports = sorted((ROOT / "conformance/reports").glob("valid_*.json"))
    invalid_reports = sorted((ROOT / "conformance/reports").glob("invalid_*.json"))
    if not valid_reports or not invalid_reports:
        failures.append("conformance/reports must include both valid_*.json and invalid_*.json fixtures")
    for rpath in valid_reports:
        errs = validate_report(json.loads(rpath.read_text(encoding="utf-8")))
        if errs:
            failures.append(f"valid report failed ({rpath.relative_to(ROOT)}): {'; '.join(errs)}")
    for rpath in invalid_reports:
        errs = validate_report(json.loads(rpath.read_text(encoding="utf-8")))
        if not errs:
            failures.append(f"invalid report unexpectedly passed ({rpath.relative_to(ROOT)})")

    valid_files = sorted((ROOT / "conformance/valid").glob("*.v.md"))
    invalid_files = sorted((ROOT / "conformance/invalid").glob("*.v.md"))
    if not valid_files or not invalid_files:
        failures.append("conformance corpus must include both valid and invalid fixtures")

    execution_files = sorted((ROOT / "conformance/execution").rglob("*.v.md"))
    for path in [*valid_files, *execution_files]:
        res = parse_document(path.read_text(encoding="utf-8"), spec_path=str(path.relative_to(ROOT)), profile="core")
        if not res.passed:
            msgs = "; ".join(d.message for d in res.diagnostics)
            failures.append(f"valid fixture failed ({path.relative_to(ROOT)}): {msgs}")

    for path in invalid_files:
        res = parse_document(path.read_text(encoding="utf-8"), spec_path=str(path.relative_to(ROOT)), profile="core")
        if res.passed:
            failures.append(f"invalid fixture unexpectedly passed ({path.relative_to(ROOT)})")

    profile_count = 0
    for profile_name, info in manifest.get("profiles", {}).items():
        pfiles = sorted((ROOT / "conformance/profiles" / profile_name).glob("*.v.md"))
        if not pfiles:
            failures.append(f"missing conformance fixtures for profile '{profile_name}'")
        profile_count += len(pfiles)
        if profile_name in EXECUTABLE_PROFILES:
            failures.extend(check_profile_verdicts(ROOT / "conformance", profile_name, info))
            continue
        for path in pfiles:
            res = parse_document(
                path.read_text(encoding="utf-8"),
                spec_path=str(path.relative_to(ROOT)),
                profile=profile_name,
            )
            if not res.passed:
                msgs = "; ".join(d.message for d in res.diagnostics)
                failures.append(f"profile fixture failed ({path.relative_to(ROOT)}): {msgs}")

    if failures:
        for msg in failures:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 1

    print(
        f"conformance ok: {len(valid_files)} valid Core fixtures passed, "
        f"{len(execution_files)} shared execution specs parsed, "
        f"{profile_count} profile fixtures passed across {len(manifest.get('profiles', {}))} profiles, "
        f"{len(invalid_files)} invalid fixtures rejected, "
        f"{len(valid_reports)} valid / {len(invalid_reports)} invalid report fixtures verified, "
        f"versions.json ({manifest.get('release')}) & doc parity ok, seal.svg valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
