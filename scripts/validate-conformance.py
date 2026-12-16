#!/usr/bin/env python3
"""Zero-dependency structural conformance validator for VerifiedMark Core v0.1."""

from __future__ import annotations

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
    "behavior",
    "tests",
    "expect failure",
    "state machine",
    "states",
    "topology",
}

MULTI_H2_PREFIXES = ("sequence:",)
SIG_RE = re.compile(r"^`([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\s*->\s*([^`]+)`$")
FILE_REF_RE = re.compile(r'@file\("([^"]*)"\)')


def check_core_doc(text: str) -> list[str]:
    """Return a list of VerifiedMark Core v0.1 violations for a specification document."""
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
    has_tests = False
    section = ""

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
                if low not in CORE_H2:
                    errors.append(f"line {idx}: unknown Core H2 section '{heading}'")
                elif low in seen_h2:
                    errors.append(f"line {idx}: duplicate Core H2 section '{heading}'")
                seen_h2.add(low)
            if low == "behavior":
                has_behavior = True
            elif low == "tests":
                has_tests = True
            section = low
            continue

        if stripped.startswith("### ") and section in ("behavior", "tests"):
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
            if ref.startswith("/") or ref.startswith("\\") or ".." in pathlib.PurePosixPath(ref).parts:
                errors.append(f"line {idx}: unsafe @file fixture path '{ref}'")

    if in_fence:
        errors.append(f"line {fence_start}: unclosed fenced code block")
    if h1_count == 0:
        errors.append("line 1: missing top-level '# <name>' heading")
    if has_behavior and has_tests:
        errors.append("document cannot declare both '## Behavior' and '## Tests'")

    return errors


def check_svg(path: pathlib.Path) -> list[str]:
    try:
        ET.parse(path)
    except ET.ParseError as exc:
        return [f"{path.relative_to(ROOT)}: invalid SVG XML: {exc}"]
    return []


def main() -> int:
    failures: list[str] = []

    for req in ("SPEC.md", "EXTENSIONS.md", "README.md", "CHANGELOG.md", "ROADMAP.md", "LICENSE", "assets/seal.svg"):
        if not (ROOT / req).is_file():
            failures.append(f"missing required file: {req}")

    failures.extend(check_svg(ROOT / "assets/seal.svg"))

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

    if failures:
        for msg in failures:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 1

    print(
        f"conformance ok: {len(valid_files)} valid fixtures passed, "
        f"{len(invalid_files)} invalid fixtures rejected, seal.svg valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
