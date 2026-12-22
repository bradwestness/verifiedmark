"""Zero-dependency CLI for VerifiedMark Core v0.2 linting, AST parsing, and report validation."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any, Sequence

from verifiedmark.model import Diagnostic
from verifiedmark.parser import PROFILE_IDS, infer_profile_from_path, parse_document
from verifiedmark.report import AST_SCHEMA_VERSION, REPORT_SCHEMA_VERSION, build_report, validate_report

SPEC_SUFFIX = ".v.md"
IGNORED_DIRS = frozenset({".git", "node_modules", "bin", "obj", "target", ".floorplan-cache", "__pycache__"})


def discover_spec_files(paths: Sequence[pathlib.Path]) -> tuple[list[pathlib.Path], list[Diagnostic]]:
    """Expand files and directories into sorted `*.v.md` specification paths."""
    found: list[pathlib.Path] = []
    diagnostics: list[Diagnostic] = []
    for raw in paths:
        if not raw.exists():
            diagnostics.append(
                Diagnostic(stage="tool", message=f"path not found: {raw}", spec=str(raw))
            )
            continue
        if raw.is_file():
            found.append(raw)
            continue
        for item in sorted(raw.rglob(f"*{SPEC_SUFFIX}")):
            if any(part in IGNORED_DIRS for part in item.parts):
                continue
            if item.is_file():
                found.append(item)
    return found, diagnostics


def run_check(
    paths: Sequence[str],
    *,
    profile: str = "auto",
    as_json: bool = False,
    out: Any = None,
    err: Any = None,
) -> int:
    stdout = out if out is not None else sys.stdout
    stderr = err if err is not None else sys.stderr
    files, diagnostics = discover_spec_files([pathlib.Path(p) for p in paths])

    examples_checked = 0
    state_machines = 0
    unchecked_exports = 0
    used_profiles: set[str] = set()
    for file_path in files:
        file_profile = infer_profile_from_path(file_path.name) if profile == "auto" else profile
        used_profiles.add(file_profile)
        text = file_path.read_text(encoding="utf-8")
        res = parse_document(text, spec_path=str(file_path), profile=file_profile)
        diagnostics.extend(res.diagnostics)
        if res.spec is not None:
            state_machines += len(res.spec.state_machines)
            for fn in res.spec.functions:
                if fn.unchecked_reason is not None:
                    unchecked_exports += 1
                if fn.examples is not None:
                    examples_checked += len(fn.examples.rows)

    if profile == "auto":
        report_profile = next(iter(used_profiles)) if len(used_profiles) == 1 else "core"
    else:
        report_profile = profile

    report = build_report(
        diagnostics=diagnostics,
        specs_checked=len(files),
        profile=PROFILE_IDS[report_profile],
        examples_checked=examples_checked,
        state_machines_verified=state_machines,
        unchecked_exports=unchecked_exports,
    )

    if as_json:
        print(json.dumps(report, indent=2), file=stdout)
    elif report["passed"]:
        print(f"PASS  {report['message']}", file=stdout)
    else:
        print(f"FAIL  {report['message']}", file=stderr)
        for diag in report["diagnostics"]:
            loc = f"{diag.get('spec', '<spec>')}:{diag['line']}" if diag.get("line") else diag.get("spec", "<spec>")
            print(f"  [{diag['stage']}] {loc}: {diag['message']}", file=stderr)

    return 0 if report["passed"] else 1


def run_parse(
    target: str,
    *,
    profile: str = "auto",
    out: Any = None,
    err: Any = None,
    stdin: Any = None,
) -> int:
    stdout = out if out is not None else sys.stdout
    stderr = err if err is not None else sys.stderr
    inp = stdin if stdin is not None else sys.stdin

    if target == "-":
        text = inp.read()
        spec_name = "<stdin>"
        effective_profile = "core" if profile == "auto" else profile
    else:
        path = pathlib.Path(target)
        if not path.is_file():
            print(f"ERROR: file not found: {target}", file=stderr)
            return 2
        text = path.read_text(encoding="utf-8")
        spec_name = str(path)
        effective_profile = infer_profile_from_path(path.name) if profile == "auto" else profile

    res = parse_document(text, spec_path=spec_name, profile=effective_profile)
    payload: dict[str, Any] = {
        "schema_version": AST_SCHEMA_VERSION,
        "passed": res.passed,
        "profile": PROFILE_IDS[effective_profile],
        "diagnostics": [d.to_dict() for d in res.diagnostics],
    }
    if res.spec is not None:
        payload["spec"] = res.spec.to_dict()

    print(json.dumps(payload, indent=2), file=stdout)
    return 0 if res.passed else 1


def run_validate_report(target: str, *, out: Any = None, err: Any = None, stdin: Any = None) -> int:
    stdout = out if out is not None else sys.stdout
    stderr = err if err is not None else sys.stderr
    inp = stdin if stdin is not None else sys.stdin

    if target == "-":
        raw = inp.read()
    else:
        path = pathlib.Path(target)
        if not path.is_file():
            print(f"ERROR: file not found: {target}", file=stderr)
            return 2
        raw = path.read_text(encoding="utf-8")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"FAIL  invalid JSON: {exc}", file=stderr)
        return 1

    errors = validate_report(data)
    if errors:
        for msg in errors:
            print(f"FAIL  {msg}", file=stderr)
        return 1

    print(f"PASS  valid {REPORT_SCHEMA_VERSION} document.", file=stdout)
    return 0


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="verifiedmark",
        description="VerifiedMark Core v0.2 reference parser, conformance linter, and report validator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    profile_choices = ["auto", *sorted(PROFILE_IDS.keys())]

    p_check = sub.add_parser("check", help="Lint one or more VerifiedMark (*.v.md) spec files or directories.")
    p_check.add_argument("paths", nargs="+", help="Spec file(s) or directory paths to check.")
    p_check.add_argument(
        "--profile",
        choices=profile_choices,
        default="auto",
        help="VerifiedMark profile rules to apply (default: auto-detect from *.ext.v.md suffix).",
    )
    p_check.add_argument("--json", action="store_true", help="Emit verifiedmark-report/0.2 JSON.")

    p_parse = sub.add_parser("parse", help="Parse a VerifiedMark spec and emit verifiedmark-ast/0.2 JSON.")
    p_parse.add_argument("file", help="Path to spec file, or '-' to read from stdin.")
    p_parse.add_argument(
        "--profile",
        choices=profile_choices,
        default="auto",
        help="VerifiedMark profile rules to apply (default: auto-detect from *.ext.v.md suffix).",
    )

    p_val = sub.add_parser("validate-report", help="Validate a JSON file against verifiedmark-report/0.2.")
    p_val.add_argument("file", help="Path to JSON report file, or '-' to read from stdin.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        return run_check(args.paths, profile=args.profile, as_json=args.json)
    if args.command == "parse":
        return run_parse(args.file, profile=args.profile)
    if args.command == "validate-report":
        return run_validate_report(args.file)
    return 2
