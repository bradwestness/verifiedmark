"""VerifiedMark report (verifiedmark-report/0.5, v0.4, v0.3, & v0.2) builder and structural validator."""

from __future__ import annotations

import re
from typing import Any

from verifiedmark.model import Diagnostic

REPORT_SCHEMA_VERSION = "verifiedmark-report/0.5"
AST_SCHEMA_VERSION = "verifiedmark-ast/0.5"
SUPPORTED_REPORT_SCHEMA_VERSIONS = frozenset(
    {
        "verifiedmark-report/0.2",
        "verifiedmark-report/0.3",
        "verifiedmark-report/0.4",
        "verifiedmark-report/0.5",
    }
)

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
        "vacuity",
        "coverage",
        "mutation",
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
        "summary",
        "diagnostics",
        "reports",
        "digests",
        "evidence",
        "extensions",
    }
)
ALLOWED_V02_REPORT_KEYS = ALLOWED_REPORT_KEYS - {"evidence"}
ALLOWED_EVIDENCE_KEYS = frozenset(
    {"spec", "spec_digest", "core", "profile", "effective_policy", "checked_inputs", "artifact", "eligible"}
)
REQUIRED_EVIDENCE_KEYS = ALLOWED_EVIDENCE_KEYS - {"artifact"}
CORE_ID_RE = re.compile(r"^verifiedmark-core/[0-9]+\.[0-9]+$")

SUMMARY_INT_KEYS = frozenset(
    {
        "specs_checked",
        "proofs_proved",
        "proofs_cached",
        "examples_checked",
        "state_machines_verified",
        "fuzz_runs",
        "simulations_run",
        "unchecked_exports",
    }
)

ALLOWED_SUMMARY_KEYS = SUMMARY_INT_KEYS | frozenset({"stub_checks", "branch_coverage", "mutation_completeness"})

ALLOWED_DIAGNOSTIC_KEYS = frozenset(
    {
        "stage",
        "severity",
        "code",
        "spec",
        "file",
        "target",
        "line",
        "column",
        "end_line",
        "end_column",
        "message",
        "witness",
    }
)

PROFILE_ID_RE = re.compile(r"^verifiedmark-[a-z0-9-]+/[0-9]+\.[0-9]+$")
DIGEST_RE = re.compile(r"^(sha256|blake3):[0-9a-f]{64}$")


def build_report(
    *,
    diagnostics: list[Diagnostic],
    specs_checked: int,
    profile: str = "verifiedmark-core/0.5",
    tool_name: str = "verifiedmark",
    tool_version: str = "0.5.0",
    examples_checked: int = 0,
    state_machines_verified: int = 0,
    unchecked_exports: int = 0,
) -> dict[str, Any]:
    """Build a report conforming strictly to verifiedmark-report/0.5."""
    errors = [d for d in diagnostics if d.severity == "error"]
    passed = len(errors) == 0
    stage = "ok" if passed else errors[0].stage
    message = (
        f"Checked {specs_checked} spec(s): all Core v0.5 structural checks passed."
        if passed
        else f"Failed {len(errors)} check(s) across {specs_checked} spec(s): {errors[0].message}"
    )
    summary: dict[str, Any] = {
        "specs_checked": specs_checked,
        "examples_checked": examples_checked,
        "state_machines_verified": state_machines_verified,
    }
    if unchecked_exports > 0:
        summary["unchecked_exports"] = unchecked_exports
    report: dict[str, Any] = {
        "schema_version": REPORT_SCHEMA_VERSION,
        "profile": profile,
        "tool": {"name": tool_name, "version": tool_version},
        "passed": passed,
        "stage": stage,
        "message": message,
        "summary": summary,
        "diagnostics": [d.to_dict() for d in diagnostics],
    }
    return report


def validate_report(data: object) -> list[str]:
    """Validate a JSON object against verifiedmark-report/0.3 (and frozen v0.2) rules."""
    if not isinstance(data, dict):
        return ["report root must be a JSON object"]

    errors: list[str] = []
    schema_version = data.get("schema_version")
    if schema_version not in SUPPORTED_REPORT_SCHEMA_VERSIONS:
        errors.append(
            f"schema_version must be one of {sorted(SUPPORTED_REPORT_SCHEMA_VERSIONS)}"
        )
    allowed_keys = ALLOWED_V02_REPORT_KEYS if schema_version == "verifiedmark-report/0.2" else ALLOWED_REPORT_KEYS
    extra = set(data.keys()) - allowed_keys
    if extra:
        errors.append(f"unexpected top-level keys: {sorted(extra)}")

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
        errors.extend(_validate_summary(summary))

    diagnostics = data.get("diagnostics")
    if not isinstance(diagnostics, list):
        errors.append("'diagnostics' must be an array")
        return errors

    if passed is False and len(diagnostics) == 0:
        errors.append("failed report (passed=false) must include at least one diagnostic")

    for idx, diag in enumerate(diagnostics):
        errors.extend(_validate_diagnostic(diag, idx, passed))

    reports = data.get("reports")
    if reports is not None:
        if not isinstance(reports, list):
            errors.append("'reports' must be an array")
        else:
            for idx, child in enumerate(reports):
                for c_err in validate_report(child):
                    errors.append(f"reports[{idx}]: {c_err}")
                if passed is True and isinstance(child, dict) and child.get("passed") is False:
                    errors.append(f"passed report cannot contain failing child reports[{idx}]")

    digests = data.get("digests")
    if digests is not None:
        if not isinstance(digests, dict):
            errors.append("'digests' must be an object")
        else:
            for k, v in digests.items():
                if not isinstance(k, str) or not k:
                    errors.append("digests keys must be non-empty strings")
                elif not isinstance(v, str) or not DIGEST_RE.match(v):
                    errors.append(f"digests['{k}'] must match 'sha256:<64 hex>' or 'blake3:<64 hex>'")

    evidence = data.get("evidence")
    if evidence is not None and schema_version in (
        "verifiedmark-report/0.3",
        "verifiedmark-report/0.4",
        "verifiedmark-report/0.5",
    ):
        errors.extend(_validate_evidence_list(evidence))

    return errors


def _validate_evidence_list(evidence: object) -> list[str]:
    if not isinstance(evidence, list):
        return ["'evidence' must be an array"]
    errs: list[str] = []
    for idx, item in enumerate(evidence):
        prefix = f"evidence[{idx}]"
        if not isinstance(item, dict):
            errs.append(f"{prefix} must be an object")
            continue
        extra = set(item.keys()) - ALLOWED_EVIDENCE_KEYS
        if extra:
            errs.append(f"{prefix} has unexpected keys: {sorted(extra)}")
        missing = REQUIRED_EVIDENCE_KEYS - set(item.keys())
        if missing:
            errs.append(f"{prefix} missing required keys: {sorted(missing)}")
            continue
        if not isinstance(item["spec"], str) or not item["spec"]:
            errs.append(f"{prefix}.spec must be a non-empty string")
        if not isinstance(item["spec_digest"], str) or not DIGEST_RE.match(item["spec_digest"]):
            errs.append(f"{prefix}.spec_digest must match 'sha256:<64 hex>' or 'blake3:<64 hex>'")
        if not isinstance(item["core"], str) or not CORE_ID_RE.match(item["core"]):
            errs.append(f"{prefix}.core must match 'verifiedmark-core/<major>.<minor>'")
        if not isinstance(item["profile"], str) or not PROFILE_ID_RE.match(item["profile"]):
            errs.append(f"{prefix}.profile must match 'verifiedmark-<profile>/<major>.<minor>'")
        if not isinstance(item["eligible"], bool):
            errs.append(f"{prefix}.eligible must be a boolean")
        errs.extend(_validate_effective_policy(item["effective_policy"], f"{prefix}.effective_policy"))
        checked = item["checked_inputs"]
        if not isinstance(checked, dict):
            errs.append(f"{prefix}.checked_inputs must be an object")
        else:
            for k, v in checked.items():
                if not isinstance(k, str) or not k:
                    errs.append(f"{prefix}.checked_inputs keys must be non-empty strings")
                elif not isinstance(v, str) or not DIGEST_RE.match(v):
                    errs.append(f"{prefix}.checked_inputs['{k}'] must match 'sha256:<64 hex>' or 'blake3:<64 hex>'")
        artifact = item.get("artifact")
        if artifact is not None:
            if not isinstance(artifact, dict) or set(artifact.keys()) != {"path", "digest", "abi"}:
                errs.append(f"{prefix}.artifact must contain exactly keys ['abi', 'digest', 'path']")
            else:
                if not isinstance(artifact["path"], str) or not artifact["path"]:
                    errs.append(f"{prefix}.artifact.path must be a non-empty string")
                if not isinstance(artifact["digest"], str) or not DIGEST_RE.match(artifact["digest"]):
                    errs.append(f"{prefix}.artifact.digest must match 'sha256:<64 hex>' or 'blake3:<64 hex>'")
                if not isinstance(artifact["abi"], str) or not artifact["abi"]:
                    errs.append(f"{prefix}.artifact.abi must be a non-empty string")
    return errs


def _validate_effective_policy(policy: object, prefix: str) -> list[str]:
    if not isinstance(policy, dict):
        return [f"{prefix} must be an object"]
    errs: list[str] = []
    extra = set(policy.keys()) - {"permissions", "overflow", "limits"}
    if extra:
        errs.append(f"{prefix} has unexpected keys: {sorted(extra)}")
    if policy.get("overflow") not in ("unbounded", "checked", "bv"):
        errs.append(f"{prefix}.overflow must be 'unbounded', 'checked', or 'bv'")
    perms = policy.get("permissions")
    if not isinstance(perms, dict):
        errs.append(f"{prefix}.permissions must be an object")
    else:
        if perms.get("mode") not in ("only", "allow", "deny", "unspecified"):
            errs.append(f"{prefix}.permissions.mode is invalid")
        caps = perms.get("capabilities")
        if not isinstance(caps, list) or not all(isinstance(c, str) and c for c in caps):
            errs.append(f"{prefix}.permissions.capabilities must be an array of non-empty strings")
        denied = perms.get("denied")
        if denied is not None and (not isinstance(denied, list) or not all(isinstance(c, str) and c for c in denied)):
            errs.append(f"{prefix}.permissions.denied must be an array of non-empty strings")
    limits = policy.get("limits")
    if limits is not None and (
        not isinstance(limits, dict)
        or not all(isinstance(k, str) and isinstance(v, str) for k, v in limits.items())
    ):
        errs.append(f"{prefix}.limits must map strings to strings")
    return errs


def _validate_completeness_metric(metric: object, field_name: str) -> list[str]:
    if not isinstance(metric, dict):
        return [f"summary.{field_name} must be an object"]
    errs: list[str] = []
    expected = {"count", "total"}
    if set(metric.keys()) != expected:
        errs.append(f"summary.{field_name} must contain exactly keys {sorted(expected)}")
        return errs
    count = metric["count"]
    total = metric["total"]
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        errs.append(f"summary.{field_name}.count must be a non-negative integer")
    if isinstance(total, bool) or not isinstance(total, int) or total < 0:
        errs.append(f"summary.{field_name}.total must be a non-negative integer")
    if not errs and count > total:
        errs.append(f"summary.{field_name}.count ({count}) cannot exceed total ({total})")
    return errs


def _validate_summary(summary: object) -> list[str]:
    if not isinstance(summary, dict):
        return ["'summary' must be an object"]
    errs: list[str] = []
    extra_summary = set(summary.keys()) - ALLOWED_SUMMARY_KEYS
    if extra_summary:
        errs.append(f"unexpected summary keys: {sorted(extra_summary)}")
    for key, val in summary.items():
        if key in SUMMARY_INT_KEYS:
            if isinstance(val, bool) or not isinstance(val, int) or val < 0:
                errs.append(f"summary.{key} must be a non-negative integer")
        elif key in ("stub_checks", "branch_coverage", "mutation_completeness"):
            errs.extend(_validate_completeness_metric(val, key))
    return errs


def _validate_diagnostic(diag: object, idx: int, passed: object) -> list[str]:
    if not isinstance(diag, dict):
        return [f"diagnostics[{idx}] must be an object"]
    errs: list[str] = []
    extra = set(diag.keys()) - ALLOWED_DIAGNOSTIC_KEYS
    if extra:
        errs.append(f"diagnostics[{idx}] has unexpected keys: {sorted(extra)}")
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
    file_val = diag.get("file")
    if file_val is not None and (not isinstance(file_val, str) or not file_val):
        errs.append(f"diagnostics[{idx}].file must be a non-empty string")
    for pos_key in ("line", "column", "end_line", "end_column"):
        val = diag.get(pos_key)
        if val is not None and (isinstance(val, bool) or not isinstance(val, int) or val < 1):
            errs.append(f"diagnostics[{idx}].{pos_key} must be a positive integer")
    line = diag.get("line")
    end_line = diag.get("end_line")
    if isinstance(line, int) and isinstance(end_line, int) and not isinstance(line, bool) and not isinstance(end_line, bool):
        if end_line < line:
            errs.append(f"diagnostics[{idx}].end_line ({end_line}) cannot be less than line ({line})")
    return errs
