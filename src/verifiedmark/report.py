"""VerifiedMark report (verifiedmark-report/0.1) builder and structural validator."""

from __future__ import annotations

import re
from typing import Any

from verifiedmark.model import Diagnostic

REPORT_SCHEMA_VERSION = "verifiedmark-report/0.1"
AST_SCHEMA_VERSION = "verifiedmark-ast/0.1"

VALID_STAGES = frozenset(
    {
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
)

ALLOWED_REPORT_KEYS = frozenset(
    {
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
)

ALLOWED_SUMMARY_KEYS = frozenset(
    {
        "specs_checked",
        "proofs_proved",
        "proofs_cached",
        "examples_checked",
        "state_machines_verified",
        "fuzz_runs",
        "simulations_run",
    }
)

PROFILE_ID_RE = re.compile(r"^verifiedmark-[a-z0-9-]+/[0-9]+\.[0-9]+$")


def build_report(
    *,
    diagnostics: list[Diagnostic],
    specs_checked: int,
    profile: str = "verifiedmark-core/0.1",
    tool_name: str = "verifiedmark",
    tool_version: str = "0.1.0",
    examples_checked: int = 0,
    state_machines_verified: int = 0,
) -> dict[str, Any]:
    """Build a report conforming strictly to verifiedmark-report/0.1."""
    errors = [d for d in diagnostics if d.severity == "error"]
    passed = len(errors) == 0
    stage = "ok" if passed else errors[0].stage
    message = (
        f"Checked {specs_checked} spec(s): all Core v0.1 structural checks passed."
        if passed
        else f"Failed {len(errors)} check(s) across {specs_checked} spec(s): {errors[0].message}"
    )
    report: dict[str, Any] = {
        "schema_version": REPORT_SCHEMA_VERSION,
        "profile": profile,
        "tool": {"name": tool_name, "version": tool_version},
        "passed": passed,
        "stage": stage,
        "message": message,
        "summary": {
            "specs_checked": specs_checked,
            "examples_checked": examples_checked,
            "state_machines_verified": state_machines_verified,
        },
        "diagnostics": [d.to_dict() for d in diagnostics],
    }
    if not passed and errors[0].witness is not None:
        report["witness"] = errors[0].witness
    return report


def validate_report(data: object) -> list[str]:
    """Validate a JSON object against verifiedmark-report/0.1 rules."""
    if not isinstance(data, dict):
        return ["report root must be a JSON object"]

    errors: list[str] = []
    extra = set(data.keys()) - ALLOWED_REPORT_KEYS
    if extra:
        errors.append(f"unexpected top-level keys: {sorted(extra)}")

    if data.get("schema_version") != REPORT_SCHEMA_VERSION:
        errors.append(f"schema_version must be '{REPORT_SCHEMA_VERSION}'")

    profile = data.get("profile")
    if profile is not None and (not isinstance(profile, str) or not PROFILE_ID_RE.match(profile)):
        errors.append(f"invalid profile identifier '{profile}'")

    passed = data.get("passed")
    if not isinstance(passed, bool):
        errors.append("'passed' must be a boolean")

    stage = data.get("stage")
    if stage is not None and stage not in (VALID_STAGES | {"ok"}):
        errors.append(f"invalid top-level stage '{stage}'")

    summary = data.get("summary")
    if summary is not None:
        if not isinstance(summary, dict):
            errors.append("'summary' must be an object")
        else:
            extra_summary = set(summary.keys()) - ALLOWED_SUMMARY_KEYS
            if extra_summary:
                errors.append(f"unexpected summary keys: {sorted(extra_summary)}")
            for key, val in summary.items():
                if isinstance(val, bool) or not isinstance(val, int) or val < 0:
                    errors.append(f"summary.{key} must be a non-negative integer")

    diagnostics = data.get("diagnostics")
    if not isinstance(diagnostics, list):
        errors.append("'diagnostics' must be an array")
        return errors

    if passed is False and len(diagnostics) == 0:
        errors.append("failed report (passed=false) must include at least one diagnostic")

    for idx, diag in enumerate(diagnostics):
        errors.extend(_validate_diagnostic(diag, idx, passed))

    return errors


def _validate_diagnostic(diag: object, idx: int, passed: object) -> list[str]:
    if not isinstance(diag, dict):
        return [f"diagnostics[{idx}] must be an object"]
    errs: list[str] = []
    if diag.get("stage") not in VALID_STAGES:
        errs.append(f"diagnostics[{idx}].stage '{diag.get('stage')}' is invalid")
    msg = diag.get("message")
    if not isinstance(msg, str) or not msg:
        errs.append(f"diagnostics[{idx}].message must be a non-empty string")
    sev = diag.get("severity", "error")
    if sev not in ("error", "warning"):
        errs.append(f"diagnostics[{idx}].severity '{sev}' is invalid")
    if passed is True and sev == "error":
        errs.append(f"passed report cannot contain error-severity diagnostics[{idx}]")
    line = diag.get("line")
    if line is not None and (isinstance(line, bool) or not isinstance(line, int) or line < 1):
        errs.append(f"diagnostics[{idx}].line must be a positive integer")
    return errs
