#!/usr/bin/env python3
"""Zero-dependency conformance validator powered by the reference `verifiedmark` package."""

from __future__ import annotations

import json
import pathlib
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from verifiedmark.parser import parse_document  # noqa: E402
from verifiedmark.report import validate_report  # noqa: E402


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
    if not isinstance(schema_id, str) or not schema_id.startswith("https://verifiedmark.westness.cc/schemas/"):
        errors.append(f"{path.relative_to(ROOT)}: invalid $id '{schema_id}'")
    if not isinstance(data.get("title"), str) or not data["title"]:
        errors.append(f"{path.relative_to(ROOT)}: missing title")
    return errors


def main() -> int:
    failures: list[str] = []

    for req in (
        "SPEC.md",
        "EXTENSIONS.md",
        "ORACLE.md",
        "README.md",
        "CHANGELOG.md",
        "ROADMAP.md",
        "LICENSE",
        "pyproject.toml",
        "assets/seal.svg",
        "profiles/wasm.md",
        "profiles/dotnet.md",
        "profiles/rust.md",
        "schemas/ast.v0.1.schema.json",
        "schemas/verify-report.v0.1.schema.json",
        "schemas/oracle-mcp.v0.1.schema.json",
        "docs/Home.md",
        "docs/_Sidebar.md",
        "site/index.html",
        "site/styles.css",
    ):
        if not (ROOT / req).is_file():
            failures.append(f"missing required file: {req}")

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

    for path in valid_files:
        res = parse_document(path.read_text(encoding="utf-8"), spec_path=str(path.relative_to(ROOT)), profile="core")
        if not res.passed:
            msgs = "; ".join(d.message for d in res.diagnostics)
            failures.append(f"valid fixture failed ({path.relative_to(ROOT)}): {msgs}")

    for path in invalid_files:
        res = parse_document(path.read_text(encoding="utf-8"), spec_path=str(path.relative_to(ROOT)), profile="core")
        if res.passed:
            failures.append(f"invalid fixture unexpectedly passed ({path.relative_to(ROOT)})")

    profile_count = 0
    for profile_name, pattern in (("wasm", "*.wasm.v.md"), ("dotnet", "*.cs.v.md"), ("rust", "*.rs.v.md")):
        pfiles = sorted((ROOT / "conformance/profiles" / profile_name).glob(pattern))
        if not pfiles:
            failures.append(f"missing conformance fixtures for profile '{profile_name}'")
        for path in pfiles:
            res = parse_document(
                path.read_text(encoding="utf-8"),
                spec_path=str(path.relative_to(ROOT)),
                profile=profile_name,
            )
            if not res.passed:
                msgs = "; ".join(d.message for d in res.diagnostics)
                failures.append(f"profile fixture failed ({path.relative_to(ROOT)}): {msgs}")
            profile_count += 1

    if failures:
        for msg in failures:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 1

    print(
        f"conformance ok: {len(valid_files)} valid Core fixtures passed, "
        f"{profile_count} profile fixtures passed, "
        f"{len(invalid_files)} invalid fixtures rejected, "
        f"{len(valid_reports)} valid / {len(invalid_reports)} invalid report fixtures verified, seal.svg valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
