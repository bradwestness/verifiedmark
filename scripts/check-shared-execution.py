#!/usr/bin/env python3
"""Check a common proof, examples, and counterexample through a tool's CLI."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from verifiedmark import validate_report  # noqa: E402

FIXTURE = ROOT / "conformance/execution/inclusive-limit"
FEDERATION = ROOT / "conformance/execution/wasm-to-typescript"
WIDE_BOUNDARY = 9_007_199_254_740_993
PROFILES = {
    "dotnet": ("cs", "WithinLimit", "long"),
    "go": ("go", "WithinLimit", "i64"),
    "javascript": ("js", "withinLimit", "i64"),
    "python": ("py", "within_limit", "i64"),
    "rust": ("rs", "within_limit", "i64"),
    "typescript": ("ts", "withinLimit", "i64"),
    "wasm": ("trn", "within_limit", "i64"),
}
EXTRA_EXPORTS = {
    "dotnet": "    public static bool Extra() => false;",
    "go": "func Extra() bool { return false }",
    "javascript": "/** @returns {boolean} */\nexport function extra() { return false; }",
    "python": "def extra() -> bool:\n    return False",
    "rust": "pub fn extra() -> bool { false }",
    "typescript": "export function extra(): boolean { return false; }",
    "wasm": "  (fn extra (params) (eff) (ret bool) (body (ret false)))",
}


def materialize(
    workspace: Path, profile: str, negative: bool, boundary: int = 7,
    *, extra_export: bool = False, checked_overflow: bool = False,
) -> Path:
    suffix, name, argument_type = PROFILES[profile]
    spec = workspace / f"limit.{suffix}.v.md"
    text = (FIXTURE / "limit.v.md").read_text(encoding="utf-8")
    spec_text = substitute_boundary(text, boundary).replace(
        "within_limit(value: i64)", f"{name}(value: {argument_type})",
    )
    if checked_overflow:
        spec_text = spec_text.replace(
            "## Behavior",
            "## Limits\n\n- Overflow: checked\n\n## Behavior",
        ).replace(
            "- Returns `result == (value <= 7)`",
            "- Returns `result == (value + 1 <= 8)`",
        )
    spec.write_text(spec_text, encoding="utf-8")
    source_name = f"limit.{suffix}"
    source = (FIXTURE / source_name).read_text(encoding="utf-8")
    source_dir = workspace
    if profile == "wasm":
        source_dir = workspace / ".trn"
        source_dir.mkdir()
        inclusive, exclusive = "(le value 7)", "(lt value 7)"
    else:
        inclusive, exclusive = "value <= 7", "value < 7"
    if checked_overflow:
        overflow_expr = "(le (add value 1) 8)" if profile == "wasm" else (
            "value + 1n <= 8n" if profile in {"javascript", "typescript"} else "value + 1 <= 8"
        )
        old_expr = "value <= 7n" if profile in {"javascript", "typescript"} else inclusive
        if source.count(old_expr) != 1:
            raise ValueError(f"expected a single boundary comparison in {source_name}")
        source = source.replace(old_expr, overflow_expr)
    elif negative:
        if source.count(inclusive) != 1:
            raise ValueError(f"expected a single boundary comparison in {source_name}")
        source = source.replace(inclusive, exclusive)
    if extra_export:
        extra = EXTRA_EXPORTS[profile]
        if profile in {"dotnet", "wasm"}:
            closing = "}" if profile == "dotnet" else ")"
            source = source.rstrip().removesuffix(closing).rstrip() + f"\n{extra}\n{closing}\n"
        else:
            source += f"\n{extra}\n"
    (source_dir / source_name).write_text(substitute_boundary(source, boundary), encoding="utf-8")
    if profile == "go":
        (workspace / "go.mod").write_text("module example.com/limit\n\ngo 1.26.0\n", encoding="utf-8")
    if profile == "rust":
        (workspace / "Cargo.toml").write_text(
            '[package]\nname = "limit"\nversion = "0.0.0"\nedition = "2024"\n'
            '[lib]\npath = "limit.rs"\n',
            encoding="utf-8",
        )
    return spec


def substitute_boundary(source: str, boundary: int) -> str:
    return re.sub(r"(?<![\w.])[678](?![\d.])", lambda match: str(boundary + int(match[0]) - 7), source)


def require_boundary_witness(report: dict, boundary: int) -> None:
    for diagnostic in report["diagnostics"]:
        witness = diagnostic.get("witness", {})
        value = witness.get("inputs", {}).get("value")
        if type(value) in (int, str) and value in (boundary, str(boundary)):
            return
    raise ValueError(f"the proof refutation did not report value = {boundary}")


def verify(
    profile: str,
    command: list[str],
    profile_id: str,
    *,
    negative: bool = False,
    append: str = "",
    wrong_example: bool = False,
    missing_import: bool = False,
    extra_export: bool = False,
    checked_overflow: bool = False,
    boundary: int = 7,
    replace_perm: str | None = None,
    stdio_table: bool = False,
    replace_fn_body: str | None = None,
) -> tuple[int, dict]:
    with TemporaryDirectory(prefix=f"verifiedmark-{profile}-") as directory:
        workspace = Path(directory)
        spec = materialize(
            workspace, profile, negative, boundary,
            extra_export=extra_export, checked_overflow=checked_overflow,
        )
        if wrong_example or missing_import or replace_perm or stdio_table or replace_fn_body is not None:
            markdown = spec.read_text(encoding="utf-8")
            if replace_perm:
                markdown = markdown.replace("- Only: `pure`", replace_perm)
            if replace_fn_body is not None:
                lines = markdown.splitlines()
                h3_idx = next((i for i, ln in enumerate(lines) if ln.startswith("### ")), -1)
                if h3_idx < 0:
                    raise ValueError(f"missing H3 function heading in {spec}")
                markdown = "\n".join(lines[: h3_idx + 1]) + "\n\n" + replace_fn_body.strip() + "\n"
            if stdio_table:
                markdown = (
                    markdown
                    .replace("| value | returns |", "| value | stdin | returns | stderr |")
                    .replace("| --- | --- |", "| --- | --- | --- | --- |")
                    .replace("| 6 | true |", '| 6 | "" | true | "" |')
                    .replace("| 7 | true |", '| 7 | "" | true | "" |')
                    .replace("| 8 | false |", '| 8 | "" | false | "" |')
                )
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
        return run_report([*command, str(spec)], workspace, profile_id)


def run_report(
    command: list[str],
    workspace: Path,
    profile_id: str,
    schema_version: str | None = None,
) -> tuple[int, dict]:
    result = subprocess.run(
        command,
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
    if schema_version is not None and report.get("schema_version") != schema_version:
        raise ValueError(f"expected schema_version {schema_version!r}, got {report.get('schema_version')!r}")
    return result.returncode, report


def require_verdict(exit_code: int, report: dict, expected: tuple[int, bool, str]) -> None:
    actual = (exit_code, report.get("passed"), report.get("stage"))
    if actual != expected:
        raise ValueError(f"expected {expected}, got {actual}: {report['diagnostics']}")


def digest(file: Path) -> str:
    return "sha256:" + hashlib.sha256(file.read_bytes()).hexdigest()


def run_federation(terrane: str, portafilter: str, versions: dict) -> None:
    profiles = versions["profiles"]
    report_schema = versions["schemas"]["report"]["id"]
    with TemporaryDirectory(prefix="verifiedmark-federation-") as directory:
        root = Path(directory)
        source = root / ".trn/native.trn"
        source.parent.mkdir()
        copyfile(FEDERATION / "native.trn", source)
        for fixture in ("native.trn.v.md", "receiver.ts.v.md", "receiver.ts"):
            copyfile(FEDERATION / fixture, root / fixture)
        (root / "deno.json").write_text("{}\n", encoding="utf-8")
        source_digest = digest(source)
        producer = [terrane, "verify", "--json", "native.trn.v.md"]
        status, report = run_report(producer, root, profiles["wasm"]["id"], report_schema)
        require_verdict(status, report, (0, True, "ok"))
        if not report.get("summary", {}).get("proofs_proved"):
            raise ValueError("the Wasm producer did not prove its contract")

        foreign_spec = root / "native.wasm.v.md"
        copyfile(root / "native.trn.v.md", foreign_spec)
        artifact = root / "native.wasm"
        compile_artifact = [terrane, "emit", str(source), "-o", str(artifact)]
        subprocess.run(compile_artifact, cwd=root, check=True, capture_output=True, timeout=120)
        if digest(source) != source_digest:
            raise ValueError("the emitted source differs from the verified source")

        # Producer must emit structured Core 0.3 evidence[]; bind the copied spec name & emitted .wasm artifact.
        evidence = report.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"producer report missing verifiedmark-report/0.3 evidence[]: {report}")
        entry = dict(evidence[0])
        entry["spec"] = foreign_spec.name
        entry["spec_digest"] = digest(foreign_spec)
        entry["artifact"] = {"path": artifact.name, "digest": digest(artifact), "abi": "wasm-core-v1"}
        report["evidence"] = [entry]
        report["digests"] = {foreign_spec.name: digest(foreign_spec)}
        errors = validate_report(report)
        if errors:
            raise ValueError(f"invalid orchestrator receipt: {errors}")

        def write_receipt(payload: dict) -> None:
            (root / "receipts.json").write_text(
                json.dumps([{"spec": foreign_spec.name, "report": payload}]), encoding="utf-8",
            )

        write_receipt(report)
        consumer = [portafilter, "verify", "--json", "receiver.ts.v.md"]
        profile = profiles["typescript"]["id"]
        options = [*consumer, "--attestations=receipts.json"]
        status, trusted = run_report(options, root, profile, report_schema)
        require_verdict(status, trusted, (0, True, "ok"))
        if trusted["summary"].get("proofs_proved") != 1 or trusted["summary"].get("examples_checked") != 1:
            raise ValueError(f"expected a consumer proof and an executed call: {trusted['summary']}")
        status, missing = run_report(consumer, root, profile, report_schema)
        require_verdict(status, missing, (1, False, "dependencies"))

        # Ineligible evidence must be rejected at dependencies.
        ineligible = json.loads(json.dumps(report))
        ineligible["evidence"][0]["eligible"] = False
        write_receipt(ineligible)
        status, bad_elig = run_report(options, root, profile, report_schema)
        require_verdict(status, bad_elig, (1, False, "dependencies"))

        # Incompatible effective_policy.overflow must be rejected at dependencies.
        bad_policy = json.loads(json.dumps(report))
        bad_policy["evidence"][0]["effective_policy"]["overflow"] = "unbounded"
        write_receipt(bad_policy)
        status, pol_err = run_report(options, root, profile, report_schema)
        require_verdict(status, pol_err, (1, False, "dependencies"))
        write_receipt(report)

        markdown = foreign_spec.read_text(encoding="utf-8")
        foreign_spec.write_text(markdown + "\n", encoding="utf-8")
        status, stale = run_report(options, root, profile, report_schema)
        require_verdict(status, stale, (1, False, "dependencies"))
        foreign_spec.write_text(markdown, encoding="utf-8")

        # Emit another valid function with the same ABI from a separate source file so checked_inputs stays intact.
        alt_source = root / "alt_native.trn"
        alt_source.write_text(
            "(module native (fn inc (params (val value i64)) (eff) (ret i64) (body (ret value))))\n",
            encoding="utf-8",
        )
        subprocess.run([terrane, "emit", str(alt_source), "-o", str(artifact)], cwd=root, check=True, capture_output=True, timeout=120)
        status, swapped = run_report(options, root, profile, report_schema)
        require_verdict(status, swapped, (1, False, "dependencies"))
        if "artifact digest" not in swapped["diagnostics"][0]["message"].lower():
            raise ValueError(f"expected a digest mismatch: {swapped['diagnostics']}")

        # Restore artifact and tamper with the checked producer source; checked_inputs must reject it.
        subprocess.run(compile_artifact, cwd=root, check=True, capture_output=True, timeout=120)
        orig_source = source.read_text(encoding="utf-8")
        source.write_text(orig_source + "\n", encoding="utf-8")
        status, tampered_src = run_report(options, root, profile, report_schema)
        require_verdict(status, tampered_src, (1, False, "dependencies"))
        source.write_text(orig_source, encoding="utf-8")

    print(
        "PASS Wasm to TypeScript v0.3 evidence[] proof and execution, missing/ineligible/policy/stale/source/artifact checks"
    )


def run_case(
    profile: str, command: list[str], profile_id: str, negative: bool, boundary: int,
) -> None:
    exit_code, report = verify(profile, command, profile_id, negative=negative, boundary=boundary)
    expected = (1, False, "proof") if negative else (0, True, "ok")
    require_verdict(exit_code, report, expected)
    if negative:
        require_boundary_witness(report, boundary)
    else:
        summary = report.get("summary", {})
        if summary.get("proofs_proved", 0) < 1 or summary.get("examples_checked") != 3:
            raise ValueError(f"expected a proved contract and three executed examples: {summary}")


def probe_fuzz(profile: str, command: list[str], profile_id: str) -> None:
    """Observe each endpoint separately without resolving Core 0.2's ambiguous case."""
    _, name, _ = PROFILES[profile]
    cases = (
        ("singleton", 1, "7..=7", "value <= 7"),
        ("false at lower endpoint", 1, "6..=8", "value == 7"),
        ("false at upper endpoint", 1, "6..=8", "value <= 8"),
        ("two passing runs", 2, "6..=8", "value <= 7"),
        ("two runs, false at lower endpoint", 2, "6..=8", "value == 7"),
        ("two runs, false at upper endpoint", 2, "6..=8", "value <= 8"),
    )
    for label, runs, bounds, expected in cases:
        append = f"\n#### Fuzz ({runs} runs, `value`: int({bounds}))\n- `{name}(value) == ({expected})`\n"
        exit_code, report = verify(profile, command, profile_id, append=append)
        print_probe(label, exit_code, report)


def probe_gates(profile: str, command: list[str], profile_id: str) -> None:
    _, name, _ = PROFILES[profile]
    cases = (
        ("unlisted implementation function", {"extra_export": True}),
        ("wrong example row", {"wrong_example": True}),
        ("false simulation property", {
            "append": f"\n#### Simulate (2 seeds, seed_start: 10)\n- `{name}(7) == false`\n",
        }),
        ("missing foreign import before proof", {"missing_import": True, "negative": True}),
    )
    for label, options in cases:
        print_probe(label, *verify(profile, command, profile_id, **options))


def probe_core(profile: str, command: list[str], profile_id: str) -> None:
    cases = (
        ("checked overflow at i64 boundary", {"checked_overflow": True}),
        ("expect failure matching stage", {
            "negative": True,
            "append": "\n## Expect Failure\n\n- Stage: `proof`\n",
        }),
        ("expect failure wrong stage", {
            "negative": True,
            "append": "\n## Expect Failure\n\n- Stage: `scenario`\n",
        }),
        ("expect failure unexpected pass", {
            "negative": False,
            "append": "\n## Expect Failure\n\n- Stage: `proof`\n",
        }),
    )
    for label, options in cases:
        print_probe(label, *verify(profile, command, profile_id, **options))


def probe_03(profile: str, command: list[str], profile_id: str, core_id: str, report_schema: str) -> None:
    """Exercise Core 0.3 & Report 0.3 requirements through the verifier's public CLI."""
    _, name, _ = PROFILES[profile]

    # 1. Passing verification must emit verifiedmark-report/0.3 with valid evidence[].
    code, base = verify(profile, command, profile_id)
    require_verdict(code, base, (0, True, "ok"))
    if base.get("schema_version") != report_schema:
        raise ValueError(f"expected schema_version {report_schema!r}, got {base.get('schema_version')!r}")
    ev = base.get("evidence")
    if not isinstance(ev, list) or not ev:
        raise ValueError(f"passing Core 0.3 report missing evidence[]: {base}")
    entry = ev[0]
    if entry.get("core") != core_id or entry.get("profile") != profile_id or entry.get("eligible") is not True:
        raise ValueError(f"invalid evidence[0] header: {entry}")
    if not entry.get("checked_inputs"):
        raise ValueError(f"evidence[0].checked_inputs must record verified source files: {entry}")
    print(f"PASS {profile} v0.3 report evidence[] ({entry['spec']}, overflow={entry['effective_policy']['overflow']})")

    # 2. Core 0.3 rules: #43 1-run fuzz, #70 simulate let, #45 sequence participants, #67 HTTP count parse.
    checks = (
        ("fuzz 1-run singleton", (0, True, "ok"), f"\n#### Fuzz (1 runs, `value`: int(7..=7))\n- `{name}(value) == true`\n"),
        ("fuzz 1-run varying rejected (#43)", (1, False, "parse"), f"\n#### Fuzz (1 runs, `value`: int(6..=8))\n- `{name}(value) == (value <= 7)`\n"),
        ("fuzz 2-run varying accepted (#43)", (0, True, "ok"), f"\n#### Fuzz (2 runs, `value`: int(6..=8))\n- `{name}(value) == (value <= 7)`\n"),
        ("simulate let passing (#70)", (0, True, "ok"), f"\n#### Simulate (2 seeds, seed_start: 10)\n- `let ok = {name}(7)`\n- `ok == true`\n"),
        ("simulate let failing (#70)", (1, False, "simulate"), f"\n#### Simulate (2 seeds, seed_start: 10)\n- `let ok = {name}(7)`\n- `ok == false`\n"),
        ("simulate let result rejected (#70)", (1, False, "parse"), f"\n#### Simulate (2 seeds, seed_start: 10)\n- `let result = {name}(7)`\n- `result == true`\n"),
        ("simulate duplicate let rejected (#70)", (1, False, "parse"), f"\n#### Simulate (2 seeds, seed_start: 10)\n- `let ok = {name}(7)`\n- `let ok = {name}(6)`\n- `ok == true`\n"),
        ("sequence duplicate participant rejected (#45)", (1, False, "parse"), f"\n## Sequence: dup\n```mermaid\nsequenceDiagram\n    participant A as limit\n    participant A as other\n    A->>A: {name}(7)\n```\n"),
        ("sequence missing participant fails dependencies (#45)", (1, False, "dependencies"), f"\n## Sequence: missing\n```mermaid\nsequenceDiagram\n    participant Client\n    participant Missing as missing/module\n    Client->>Missing: {name}(7)\n```\n"),
        ("scenario negative http count rejected (#67)", (1, False, "parse"), f"\n#### Scenario: bad count\n- When `{name}(7)`\n- Then `http GET \"https://api.example/x\" was called -1 times`\n"),
    )
    for label, expected, snippet in checks:
        exit_code, report = verify(profile, command, profile_id, append=snippet)
        require_verdict(exit_code, report, expected)
        if report.get("schema_version") != report_schema:
            raise ValueError(f"{label}: expected {report_schema}, got {report.get('schema_version')}")
        print(f"PASS {profile} {label}")


def probe_05(profile: str, command: list[str], profile_id: str, core_id: str, report_schema: str) -> None:
    """Verify Core 0.5 and Report 0.5 rules across all six profiles."""
    # 1. Passing baseline must emit verifiedmark-report/0.5 with evidence[] and stub_checks.
    exit_code, report = verify(profile, command, profile_id)
    require_verdict(exit_code, report, (0, True, "ok"))
    if report.get("schema_version") != report_schema:
        raise ValueError(f"expected {report_schema}, got {report.get('schema_version')}")
    ev = report.get("evidence")
    if not isinstance(ev, list) or not ev:
        raise ValueError(f"Core 0.5 passing report missing evidence[]: {report}")
    entry = ev[0]
    if entry.get("core") != core_id or entry.get("profile") != profile_id or entry.get("eligible") is not True:
        raise ValueError(f"invalid evidence[0] header: {entry}")
    stub_checks = report.get("summary", {}).get("stub_checks")
    if not isinstance(stub_checks, dict) or stub_checks.get("total", 0) < 1 or stub_checks.get("count", 0) < 1:
        raise ValueError(f"Core 0.5 passing report missing non-empty summary.stub_checks: {report.get('summary')}")
    print(f"PASS {profile} v0.5 report evidence[] & stub_checks ({stub_checks})")

    # 2. Core 0.5 spec-strength & vacuity checks:
    checks: tuple[tuple[str, tuple[int, bool, str], dict], ...] = (
        (
            "silent prose export rejected at parse",
            (1, False, "parse"),
            {"replace_fn_body": "Checks whether a value fits within the limit (prose only)."},
        ),
        (
            "empty - Unchecked reason rejected at parse",
            (1, False, "parse"),
            {"replace_fn_body": "- Unchecked: ``"},
        ),
        (
            "explicit - Unchecked reason passes with unchecked_exports >= 1",
            (0, True, "ok"),
            {"replace_fn_body": "- Unchecked: `explicit migration opt-out`"},
        ),
        (
            "unbalanced bool example-only table rejected at parse",
            (1, False, "parse"),
            {"replace_fn_body": "| value | returns |\n| --- | --- |\n| 6 | true |\n| 7 | true |"},
        ),
        (
            "vacuous contract (constant stub survives) rejected at vacuity",
            (1, False, "vacuity"),
            {"replace_fn_body": "- Returns `result == true or result == false`"},
        ),
        (
            "expect failure vacuity stage passes on vacuous contract",
            (0, True, "ok"),
            {
                "replace_fn_body": "- Returns `result == true or result == false`",
                "append": "\n## Expect Failure\n\n- Stage: `vacuity`\n",
            },
        ),
    )
    for label, expected, options in checks:
        exit_code, report = verify(profile, command, profile_id, **options)
        require_verdict(exit_code, report, expected)
        if report.get("schema_version") != report_schema:
            raise ValueError(f"{label}: expected {report_schema}, got {report.get('schema_version')}")
        if "unchecked_exports" in label:
            if report.get("summary", {}).get("unchecked_exports", 0) < 1:
                raise ValueError(f"{label}: expected summary.unchecked_exports >= 1, got {report.get('summary')}")
        if expected == (1, False, "vacuity"):
            witnesses = [d.get("witness", {}) for d in report.get("diagnostics", [])]
            if not any(w.get("kind") == "vacuity" for w in witnesses):
                raise ValueError(f"{label}: expected vacuity witness, got {report.get('diagnostics')}")
        print(f"PASS {profile} {label}")


def probe_04(profile: str, command: list[str], profile_id: str, core_id: str, report_schema: str) -> None:
    """Exercise Core 0.4 & Report 0.4 requirements through the verifier's public CLI."""
    _, name, _ = PROFILES[profile]

    # 1. Passing verification must emit verifiedmark-report/0.4 with valid evidence[].
    code, base = verify(profile, command, profile_id)
    require_verdict(code, base, (0, True, "ok"))
    if base.get("schema_version") != report_schema:
        raise ValueError(f"expected schema_version {report_schema!r}, got {base.get('schema_version')!r}")
    ev = base.get("evidence")
    if not isinstance(ev, list) or not ev:
        raise ValueError(f"passing Core 0.4 report missing evidence[]: {base}")
    entry = ev[0]
    if entry.get("core") != core_id or entry.get("profile") != profile_id or entry.get("eligible") is not True:
        raise ValueError(f"invalid evidence[0] header: {entry}")
    if not entry.get("checked_inputs"):
        raise ValueError(f"evidence[0].checked_inputs must record verified source files: {entry}")
    print(f"PASS {profile} v0.4 report evidence[] ({entry['spec']}, overflow={entry['effective_policy']['overflow']})")

    # 2. Core 0.4 rules: #94 proc capability, #93 stdin/stderr, #95 Case returns.<field>/after,
    #    #96 Scenario proc/http response validation, #97 Expect Failure strict stage validation.
    checks: tuple[tuple[str, tuple[int, bool, str], dict], ...] = (
        (
            "permissions proc accepted (#94)",
            (0, True, "ok"),
            {"replace_perm": "- Only: `proc`"},
        ),
        (
            "table stdin/stderr columns pass (#93)",
            (0, True, "ok"),
            {"replace_perm": "- Only: `io`", "stdio_table": True},
        ),
        (
            "case stdin/stderr pass (#93)",
            (0, True, "ok"),
            {
                "replace_perm": "- Only: `io`",
                "append": '\n#### Case: empty stdio\n- `value`: `7`\n- `stdin`: `""`\n- `returns`: `true`\n- `stderr`: `""`\n',
            },
        ),
        (
            "case mixed returns and returns.field rejected (#95)",
            (1, False, "parse"),
            {"append": "\n#### Case: mixed returns\n- `value`: `7`\n- `returns`: `true`\n- `returns.ok`: `true`\n"},
        ),
        (
            "case after unknown param rejected (#95)",
            (1, False, "parse"),
            {"append": "\n#### Case: unknown after\n- `value`: `7`\n- `returns`: `true`\n- `after ghost`: `1`\n"},
        ),
        (
            "scenario stdin/stderr pass (#93)",
            (0, True, "ok"),
            {
                "replace_perm": "- Only: `io`",
                "append": f'\n#### Scenario: empty stdio\n- Given `stdin = ""`\n- When `{name}(7)`\n- Then `returns == true`\n- Then `stderr == ""`\n',
            },
        ),
        (
            "scenario negative proc count rejected (#96)",
            (1, False, "parse"),
            {"append": f'\n#### Scenario: bad proc count\n- When `{name}(7)`\n- Then `proc "echo" was called -1 times`\n'},
        ),
        (
            "scenario invalid http response status rejected (#96)",
            (1, False, "parse"),
            {"append": f"\n#### Scenario: bad http status\n- When `{name}(7)`\n- Then `http response status == 999`\n"},
        ),
        (
            "expect failure invalid stage rejected (#97)",
            (1, False, "parse"),
            {"negative": True, "append": "\n## Expect Failure\n\n- Stage: `bogus`\n"},
        ),
        (
            "expect failure valid proof stage passes (#97)",
            (0, True, "ok"),
            {"negative": True, "append": "\n## Expect Failure\n\n- Stage: `proof`\n"},
        ),
    )
    for label, expected, options in checks:
        exit_code, report = verify(profile, command, profile_id, **options)
        require_verdict(exit_code, report, expected)
        if report.get("schema_version") != report_schema:
            raise ValueError(f"{label}: expected {report_schema}, got {report.get('schema_version')}")
        print(f"PASS {profile} {label}")


def probe_05(profile: str, command: list[str], profile_id: str, core_id: str, report_schema: str) -> None:
    """Verify Core 0.5 and Report 0.5 rules across all six profiles."""
    # 1. Passing baseline must emit verifiedmark-report/0.5 with evidence[] and stub_checks.
    exit_code, report = verify(profile, command, profile_id)
    require_verdict(exit_code, report, (0, True, "ok"))
    if report.get("schema_version") != report_schema:
        raise ValueError(f"expected {report_schema}, got {report.get('schema_version')}")
    ev = report.get("evidence")
    if not isinstance(ev, list) or not ev:
        raise ValueError(f"Core 0.5 passing report missing evidence[]: {report}")
    entry = ev[0]
    if entry.get("core") != core_id or entry.get("profile") != profile_id or entry.get("eligible") is not True:
        raise ValueError(f"invalid evidence[0] header: {entry}")
    stub_checks = report.get("summary", {}).get("stub_checks")
    if not isinstance(stub_checks, dict) or stub_checks.get("total", 0) < 1 or stub_checks.get("count", 0) < 1:
        raise ValueError(f"Core 0.5 passing report missing non-empty summary.stub_checks: {report.get('summary')}")
    print(f"PASS {profile} v0.5 report evidence[] & stub_checks ({stub_checks})")

    # 2. Core 0.5 spec-strength & vacuity checks:
    checks: tuple[tuple[str, tuple[int, bool, str], dict], ...] = (
        (
            "silent prose export rejected at parse",
            (1, False, "parse"),
            {"replace_fn_body": "Checks whether a value fits within the limit (prose only)."},
        ),
        (
            "empty - Unchecked reason rejected at parse",
            (1, False, "parse"),
            {"replace_fn_body": "- Unchecked: ``"},
        ),
        (
            "explicit - Unchecked reason passes with unchecked_exports >= 1",
            (0, True, "ok"),
            {"replace_fn_body": "- Unchecked: `explicit migration opt-out`"},
        ),
        (
            "unbalanced bool example-only table rejected at parse",
            (1, False, "parse"),
            {"replace_fn_body": "| value | returns |\n| --- | --- |\n| 6 | true |\n| 7 | true |"},
        ),
        (
            "vacuous contract (constant stub survives) rejected at vacuity",
            (1, False, "vacuity"),
            {"replace_fn_body": "- Returns `result == true or result == false`"},
        ),
        (
            "expect failure vacuity stage passes on vacuous contract",
            (0, True, "ok"),
            {
                "replace_fn_body": "- Returns `result == true or result == false`",
                "append": "\n## Expect Failure\n\n- Stage: `vacuity`\n",
            },
        ),
    )
    for label, expected, options in checks:
        exit_code, report = verify(profile, command, profile_id, **options)
        require_verdict(exit_code, report, expected)
        if report.get("schema_version") != report_schema:
            raise ValueError(f"{label}: expected {report_schema}, got {report.get('schema_version')}")
        if "unchecked_exports" in label:
            if report.get("summary", {}).get("unchecked_exports", 0) < 1:
                raise ValueError(f"{label}: expected summary.unchecked_exports >= 1, got {report.get('summary')}")
        if expected == (1, False, "vacuity"):
            witnesses = [d.get("witness", {}) for d in report.get("diagnostics", [])]
            if not any(w.get("kind") == "vacuity" for w in witnesses):
                raise ValueError(f"{label}: expected vacuity witness, got {report.get('diagnostics')}")
        print(f"PASS {profile} {label}")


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
    probe.add_argument("--probe-core", action="store_true", help="observe checked overflow and Expect Failure handling")
    probe.add_argument("--probe-03", action="store_true", help="verify Core 0.3 and Report 0.3 requirements")
    probe.add_argument("--probe-04", action="store_true", help="verify Core 0.4 and Report 0.4 requirements")
    probe.add_argument("--probe-05", action="store_true", help="verify Core 0.5 and Report 0.5 requirements")
    probe.add_argument("--wide", action="store_true", help="check exact i64 values above 2**53")
    parser.add_argument("profile", choices=(*PROFILES, "wasm-to-typescript"))
    parser.add_argument("command", nargs=argparse.REMAINDER, help="verifier command through its JSON flag")
    args = parser.parse_args()
    if not args.command:
        parser.error("supply a verifier command, such as storeypole verify --json")
    versions = json.loads((ROOT / "versions.json").read_text(encoding="utf-8"))
    if args.profile == "wasm-to-typescript":
        if len(args.command) != 2 or args.wide or args.probe_fuzz or args.probe_gates or args.probe_core or args.probe_03 or args.probe_04 or args.probe_05:
            parser.error("supply two installed executables, terrane and portafilter")
        try:
            run_federation(*args.command, versions)
        except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            print(f"FAIL wasm-to-typescript: {error}", file=sys.stderr)
            return 1
        return 0
    key = "typescript" if args.profile == "javascript" else args.profile
    profile_id = versions["profiles"][key]["id"]
    if args.probe_03 or args.probe_04 or args.probe_05:
        if args.probe_05:
            flag, runner = "--probe-05", probe_05
        elif args.probe_04:
            flag, runner = "--probe-04", probe_04
        else:
            flag, runner = "--probe-03", probe_03
        try:
            runner(
                args.profile,
                args.command,
                profile_id,
                versions["core"]["id"],
                versions["schemas"]["report"]["id"],
            )
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            print(f"FAIL {args.profile} {flag}: {error}", file=sys.stderr)
            return 1
        return 0
    if args.probe_fuzz or args.probe_gates or args.probe_core:
        run_probe = probe_fuzz if args.probe_fuzz else (probe_gates if args.probe_gates else probe_core)
        try:
            run_probe(args.profile, args.command, profile_id)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            print(f"FAIL {args.profile}: {error}", file=sys.stderr)
            return 1
        return 0
    boundary = WIDE_BOUNDARY if args.wide else 7
    for negative, label in ((False, "inclusive boundary"), (True, "off-by-one proof refutation")):
        try:
            run_case(args.profile, args.command, profile_id, negative, boundary)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            print(f"FAIL {args.profile} {label}: {error}", file=sys.stderr)
            return 1
        print(f"PASS {args.profile} {label}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
