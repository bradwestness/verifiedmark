"""Zero-dependency CLI for VerifiedMark Core v0.1 linting, AST parsing, and report validation."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any, Sequence

from verifiedmark.model import Diagnostic
from verifiedmark.parser import PROFILE_IDS, parse_document
from verifiedmark.report import AST_SCHEMA_VERSION, build_report, validate_report

SPEC_SUFFIXES = (".md",)
IGNORED_DIRS = frozenset({".git", "node_modules", "bin", "obj", "target", ".floorplan-cache", "__pycache__"})


def discover_spec_files(paths: Sequence[pathlib.Path]) -> tuple[list[pathlib.Path], list[Diagnostic]]:
    """Expand files and directories into sorted specification paths."""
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
        for item in sorted(raw.rglob("*.md")):
            if any(part in IGNORED_DIRS for part in item.parts):
                continue
            if item.is_file():
                found.append(item)
    return found, diagnostics


def run_check(
    paths: Sequence[str],
    *,
    profile: str = "core",
    as_json: bool = False,
    out: Any = None,
    err: Any = None,
) -> int:
    stdout = out if out is not None else sys.stdout
    stderr = err if err is not None else sys.stderr
    files, diagnostics = discover_spec_files([pathlib.Path(p) for p in paths])

    examples_checked = 0
    state_machines = 0
    for file_path in files:
        text = file_path.read_text(encoding="utf-8")
        res = parse_document(text, spec_path=str(file_path), profile=profile)
        diagnostics.extend(res.diagnostics)
        if res.spec is not None:
            state_machines += len(res.spec.state_machines)
            for fn in res.spec.functions:
                if fn.examples is not None:
                    examples_checked += len(fn.examples.rows)

    report = build_report(
        diagnostics=diagnostics,
        specs_checked=len(files),
        profile=PROFILE_IDS[profile],
        examples_checked=examples_checked,
        state_machines_verified=state_machines,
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
    profile: str = "core",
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
    else:
        path = pathlib.Path(target)
        if not path.is_file():
            print(f"ERROR: file not found: {target}", file=stderr)
            return 2
        text = path.read_text(encoding="utf-8")
        spec_name = str(path)

    res = parse_document(text, spec_path=spec_name, profile=profile)
    payload: dict[str, Any] = {
        "schema_version": AST_SCHEMA_VERSION,
        "passed": res.passed,
        "profile": PROFILE_IDS[profile],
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

    print("PASS  valid verifiedmark-report/0.1 document.", file=stdout)
    return 0


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="verifiedmark",
        description="VerifiedMark Core v0.1 reference parser, conformance linter, and report validator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Lint one or more VerifiedMark spec files or directories.")
    p_check.add_argument("paths", nargs="+", help="Spec file(s) or directory paths to check.")
    p_check.add_argument(
        "--profile",
        choices=sorted(PROFILE_IDS.keys()),
        default="core",
        help="VerifiedMark profile rules to apply (default: core).",
    )
    p_check.add_argument("--json", action="store_true", help="Emit verifiedmark-report/0.1 JSON.")

    p_parse = sub.add_parser("parse", help="Parse a VerifiedMark spec and emit verifiedmark-ast/0.1 JSON.")
    p_parse.add_argument("file", help="Path to spec file, or '-' to read from stdin.")
    p_parse.add_argument(
        "--profile",
        choices=sorted(PROFILE_IDS.keys()),
        default="core",
        help="VerifiedMark profile rules to apply (default: core).",
    )

    p_val = sub.add_parser("validate-report", help="Validate a JSON file against verifiedmark-report/0.1.")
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
