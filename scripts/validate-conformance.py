#!/usr/bin/env python3
"""Zero-dependency structural conformance validator for VerifiedMark Core v0.1."""

from __future__ import annotations

import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent

CORE_H2 = {
    "permissions",
    "constants",
    "invariants",
    "limits",
    "bindings",
    "behavior",
    "interface",
    "tests",
    "expect failure",
    "state machine",
    "states",
    "topology",
}

MULTI_H2_PREFIXES = ("sequence:",)
PROFILE_EXTRA_H2: dict[str, set[str]] = {
    "wasm": {"dependencies", "includes", "entrypoint", "routes"},
    "dotnet": set(),
}
SIG_RE = re.compile(r"^`([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\s*->\s*([^`]+)`$")
FILE_REF_RE = re.compile(r'@file\("([^"]*)"\)')


def check_core_doc(text: str, extra_h2: set[str] | None = None) -> list[str]:
    """Return a list of VerifiedMark Core v0.1 (plus optional profile) violations."""
    allowed_h2 = CORE_H2 | (extra_h2 or set())
    errors: list[str] = []
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.replace("\r\n", "\n").split("\n")

    in_fence = False
    fence_ticks = 0
    fence_start = 0
    h1_count = 0
    seen_h2: set[str] = set()
    has_behavior = False
    has_interface = False
    has_tests = False
    section = ""
    seen_constants: set[str] = set()

    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        leading_ticks = len(stripped) - len(stripped.lstrip("`"))

        if in_fence:
            if leading_ticks >= fence_ticks and leading_ticks == len(stripped):
                in_fence = False
            continue

        if leading_ticks >= 3 and "`" not in stripped[leading_ticks:]:
            in_fence = True
            fence_ticks = leading_ticks
            fence_start = idx
            continue

        if stripped.startswith("# "):
            h1_count += 1
            if h1_count > 1:
                errors.append(f"line {idx}: duplicate top-level '# <name>' heading")
            section = "header"
            continue

        if stripped.startswith("## "):
            heading = stripped[3:].strip()
            low = heading.lower()
            is_multi = low == "sequence" or low.startswith(MULTI_H2_PREFIXES) or low in ("state machine", "states")
            if not is_multi:
                if low not in allowed_h2:
                    errors.append(f"line {idx}: unknown H2 section '{heading}'")
                elif low in seen_h2:
                    errors.append(f"line {idx}: duplicate H2 section '{heading}'")
                seen_h2.add(low)
            if low == "behavior":
                has_behavior = True
            elif low == "interface":
                has_interface = True
            elif low == "tests":
                has_tests = True
            section = low
            continue

        if section == "constants" and stripped.startswith("- "):
            body = stripped[2:].strip()
            if len(body) >= 3 and body.startswith("`") and body.endswith("`") and "=" in body[1:-1]:
                const_name = body[1:-1].split("=", 1)[0].strip()
                if const_name.lower() == "result":
                    errors.append(f"line {idx}: forbidden reserved constant name 'result'")
                elif const_name in seen_constants:
                    errors.append(f"line {idx}: duplicate constant '{const_name}'")
                else:
                    seen_constants.add(const_name)

        if stripped.startswith("### ") and section in ("behavior", "interface", "tests"):
            sig = stripped[4:].strip()
            m = SIG_RE.match(sig)
            if not m:
                errors.append(f"line {idx}: malformed function signature {sig!r}")
            else:
                params_raw = m.group(2).strip()
                if params_raw:
                    for part in params_raw.split(","):
                        name = part.split(":", 1)[0].strip()
                        if name.lower() == "result":
                            errors.append(f"line {idx}: forbidden reserved parameter name 'result'")

        for ref in FILE_REF_RE.findall(stripped):
            if (
                not ref
                or ref != ref.strip()
                or ref.startswith("/")
                or ref.startswith("\\")
                or ":" in ref
                or ".." in pathlib.PurePosixPath(ref).parts
                or ".." in ref
                or any(ord(ch) < 32 for ch in ref)
            ):
                errors.append(f"line {idx}: unsafe @file fixture path '{ref}'")

    if in_fence:
        errors.append(f"line {fence_start}: unclosed fenced code block")
    if h1_count == 0:
        errors.append("line 1: missing top-level '# <name>' heading")
    if sum((has_behavior, has_interface, has_tests)) > 1:
        errors.append("document may declare at most one of '## Behavior', '## Interface', or '## Tests'")

    return errors


def check_svg(path: pathlib.Path) -> list[str]:
    try:
        ET.parse(path)
    except ET.ParseError as exc:
        return [f"{path.relative_to(ROOT)}: invalid SVG XML: {exc}"]
    return []


VALID_STAGES = {
    "parse",
    "dependencies",
    "check",
    "capabilities",
    "export",
    "proof",
    "budget",
    "scenario",
    "simulate",
    "tool",
}
ALLOWED_REPORT_KEYS = {
    "schema_version",
    "profile",
    "tool",
    "passed",
    "stage",
    "message",
    "witness",
    "summary",
    "diagnostics",
    "extensions",
}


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


def check_report_instance(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["report root must be an object"]
    errors: list[str] = []
    extra = set(data.keys()) - ALLOWED_REPORT_KEYS
    if extra:
        errors.append(f"unexpected top-level keys: {sorted(extra)}")
    if data.get("schema_version") != "verifiedmark-report/0.1":
        errors.append("schema_version must be 'verifiedmark-report/0.1'")
    passed = data.get("passed")
    if not isinstance(passed, bool):
        errors.append("'passed' must be a boolean")
    stage = data.get("stage")
    if stage is not None and stage not in (VALID_STAGES | {"ok"}):
        errors.append(f"invalid top-level stage '{stage}'")
    diagnostics = data.get("diagnostics")
    if not isinstance(diagnostics, list):
        errors.append("'diagnostics' must be an array")
        return errors
    if passed is False and len(diagnostics) == 0:
        errors.append("failed report (passed=false) must include at least one diagnostic")
    for idx, diag in enumerate(diagnostics):
        if not isinstance(diag, dict):
            errors.append(f"diagnostics[{idx}] must be an object")
            continue
        if diag.get("stage") not in VALID_STAGES:
            errors.append(f"diagnostics[{idx}].stage '{diag.get('stage')}' is invalid")
        if not isinstance(diag.get("message"), str) or not diag["message"]:
            errors.append(f"diagnostics[{idx}].message must be a non-empty string")
        sev = diag.get("severity", "error")
        if sev not in ("error", "warning"):
            errors.append(f"diagnostics[{idx}].severity '{sev}' is invalid")
        if passed is True and sev == "error":
            errors.append(f"passed report cannot contain error-severity diagnostics[{idx}]")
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
        "assets/seal.svg",
        "profiles/wasm.md",
        "profiles/dotnet.md",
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
        errs = check_report_instance(json.loads(rpath.read_text(encoding="utf-8")))
        if errs:
            failures.append(f"valid report failed ({rpath.relative_to(ROOT)}): {'; '.join(errs)}")
    for rpath in invalid_reports:
        errs = check_report_instance(json.loads(rpath.read_text(encoding="utf-8")))
        if not errs:
            failures.append(f"invalid report unexpectedly passed ({rpath.relative_to(ROOT)})")

    valid_files = sorted((ROOT / "conformance/valid").glob("*.md"))
    invalid_files = sorted((ROOT / "conformance/invalid").glob("*.md"))
    if not valid_files or not invalid_files:
        failures.append("conformance corpus must include both valid and invalid fixtures")

    for path in valid_files:
        errs = check_core_doc(path.read_text(encoding="utf-8"))
        if errs:
            failures.append(f"valid fixture failed ({path.relative_to(ROOT)}): {'; '.join(errs)}")

    for path in invalid_files:
        errs = check_core_doc(path.read_text(encoding="utf-8"))
        if not errs:
            failures.append(f"invalid fixture unexpectedly passed ({path.relative_to(ROOT)})")

    profile_count = 0
    for profile_name, extra_h2 in PROFILE_EXTRA_H2.items():
        pfiles = sorted((ROOT / "conformance/profiles" / profile_name).glob("*.md"))
        if not pfiles:
            failures.append(f"missing conformance fixtures for profile '{profile_name}'")
        for path in pfiles:
            errs = check_core_doc(path.read_text(encoding="utf-8"), extra_h2=extra_h2)
            if errs:
                failures.append(f"profile fixture failed ({path.relative_to(ROOT)}): {'; '.join(errs)}")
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
