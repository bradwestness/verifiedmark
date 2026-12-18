#!/usr/bin/env python3
"""Check a common proof, examples, and counterexample through a tool's CLI."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from verifiedmark import validate_report  # noqa: E402

FIXTURE = ROOT / "conformance/execution/inclusive-limit"
PROFILES = {
    "dotnet": ("cs", "WithinLimit", "long"),
    "go": ("go", "WithinLimit", "i64"),
    "javascript": ("js", "withinLimit", "i64"),
    "python": ("py", "within_limit", "i64"),
    "rust": ("rs", "within_limit", "i64"),
    "typescript": ("ts", "withinLimit", "i64"),
    "wasm": ("trn", "within_limit", "i64"),
}


def materialize(workspace: Path, profile: str, negative: bool) -> Path:
    suffix, name, argument_type = PROFILES[profile]
    spec = workspace / f"limit.{suffix}.v.md"
    text = (FIXTURE / "limit.v.md").read_text(encoding="utf-8")
    spec.write_text(
        text.replace("within_limit(value: i64)", f"{name}(value: {argument_type})"),
        encoding="utf-8",
    )
    source_name = f"limit.{suffix}"
    source = (FIXTURE / source_name).read_text(encoding="utf-8")
    source_dir = workspace
    if profile == "wasm":
        source_dir = workspace / ".trn"
        source_dir.mkdir()
        inclusive, exclusive = "(le value 7)", "(lt value 7)"
    else:
        inclusive, exclusive = "value <= 7", "value < 7"
    if negative:
        if source.count(inclusive) != 1:
            raise ValueError(f"expected a single boundary comparison in {source_name}")
        source = source.replace(inclusive, exclusive)
    (source_dir / source_name).write_text(source, encoding="utf-8")
    if profile == "go":
        (workspace / "go.mod").write_text("module example.com/limit\n\ngo 1.26.0\n", encoding="utf-8")
    if profile == "rust":
        (workspace / "Cargo.toml").write_text(
            '[package]\nname = "limit"\nversion = "0.0.0"\nedition = "2024"\n'
            '[lib]\npath = "limit.rs"\n',
            encoding="utf-8",
        )
    return spec


def require_boundary_witness(report: dict) -> None:
    for diagnostic in report["diagnostics"]:
        witness = diagnostic.get("witness", {})
        value = witness.get("inputs", {}).get("value")
        if type(value) in (int, str) and value in (7, "7"):
            return
    raise ValueError("the proof refutation did not report value = 7")


def verify(
    profile: str,
    command: list[str],
    profile_id: str,
    *,
    negative: bool = False,
    append: str = "",
    wrong_example: bool = False,
    missing_import: bool = False,
) -> tuple[int, dict]:
    with TemporaryDirectory(prefix=f"verifiedmark-{profile}-") as directory:
        workspace = Path(directory)
        spec = materialize(workspace, profile, negative)
        if wrong_example or missing_import:
            markdown = spec.read_text(encoding="utf-8")
            if wrong_example:
                markdown = markdown.replace("| 7 | true |", "| 7 | false |")
            if missing_import:
                workspace_dependency = "missing.rs.v.md" if profile == "dotnet" else "missing.cs.v.md"
                markdown = markdown.replace(
                    "## Behavior",
                    f"## Imports\n\n- `{workspace_dependency}` (allow: `pure`)\n\n## Behavior",
                )
            spec.write_text(markdown, encoding="utf-8")
        if append:
            with spec.open("a", encoding="utf-8") as fixture:
                fixture.write(append)
        result = subprocess.run(
            [*command, str(spec)],
            cwd=workspace,
            capture_output=True,
            text=True,
            timeout=120,
        )
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise ValueError(f"no JSON report (exit {result.returncode}): {result.stderr or result.stdout}") from error

    errors = validate_report(report)
    if errors or report.get("profile") != profile_id:
        raise ValueError(f"invalid {profile_id} report: {errors or report.get('profile')}")
    return result.returncode, report


def run_case(profile: str, command: list[str], profile_id: str, negative: bool) -> None:
    exit_code, report = verify(profile, command, profile_id, negative=negative)
    expected = (1, False, "proof") if negative else (0, True, "ok")
    actual = (exit_code, report.get("passed"), report.get("stage"))
    if actual != expected:
        raise ValueError(f"expected {expected}, got {actual}: {report['diagnostics']}")
    if negative:
        require_boundary_witness(report)
    else:
        summary = report.get("summary", {})
        if summary.get("proofs_proved", 0) < 1 or summary.get("examples_checked") != 3:
            raise ValueError(f"expected a proved contract and three executed examples: {summary}")


def probe_fuzz(profile: str, command: list[str], profile_id: str) -> None:
    """Observe each endpoint separately without resolving Core 0.2's ambiguous case."""
    _, name, _ = PROFILES[profile]
    cases = (
        ("singleton", "7..=7", "value <= 7"),
        ("false at lower endpoint", "6..=8", "value == 7"),
        ("false at upper endpoint", "6..=8", "value <= 8"),
    )
    for label, bounds, expected in cases:
        append = f"\n#### Fuzz (1 runs, `value`: int({bounds}))\n- `{name}(value) == ({expected})`\n"
        exit_code, report = verify(profile, command, profile_id, append=append)
        print_probe(label, exit_code, report)


def probe_gates(profile: str, command: list[str], profile_id: str) -> None:
    _, name, _ = PROFILES[profile]
    cases = (
        ("wrong example row", {"wrong_example": True}),
        ("false simulation property", {
            "append": f"\n#### Simulate (2 seeds, seed_start: 10)\n- `{name}(7) == false`\n",
        }),
        ("missing foreign import before proof", {"missing_import": True, "negative": True}),
    )
    for label, options in cases:
        print_probe(label, *verify(profile, command, profile_id, **options))


def print_probe(label: str, exit_code: int, report: dict) -> None:
    summary = report.get("summary", {})
    print(json.dumps({
        "case": label,
        "exit": exit_code,
        "stage": report["stage"],
        "proofs_proved": summary.get("proofs_proved"),
        "examples_checked": summary.get("examples_checked"),
        "fuzz_runs": summary.get("fuzz_runs"),
        "diagnostics": report["diagnostics"],
    }))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    probe = parser.add_mutually_exclusive_group()
    probe.add_argument("--probe-fuzz", action="store_true", help="observe the one-run fuzz edge case")
    probe.add_argument("--probe-gates", action="store_true", help="observe execution and gate ordering")
    parser.add_argument("profile", choices=PROFILES)
    parser.add_argument("command", nargs=argparse.REMAINDER, help="verifier command through its JSON flag")
    args = parser.parse_args()
    if not args.command:
        parser.error("supply a verifier command, such as storeypole verify --json")
    versions = json.loads((ROOT / "versions.json").read_text(encoding="utf-8"))
    key = "typescript" if args.profile == "javascript" else args.profile
    profile_id = versions["profiles"][key]["id"]
    if args.probe_fuzz or args.probe_gates:
        run_probe = probe_fuzz if args.probe_fuzz else probe_gates
        try:
            run_probe(args.profile, args.command, profile_id)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            print(f"FAIL {args.profile}: {error}", file=sys.stderr)
            return 1
        return 0
    for negative, label in ((False, "inclusive boundary"), (True, "off-by-one proof refutation")):
        try:
            run_case(args.profile, args.command, profile_id, negative)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            print(f"FAIL {args.profile} {label}: {error}", file=sys.stderr)
            return 1
        print(f"PASS {args.profile} {label}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
