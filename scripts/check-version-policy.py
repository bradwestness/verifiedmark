#!/usr/bin/env python3
"""Enforce VerifiedMark spec/profile/schema versioning and immutability rules (VERSIONING.md)."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


def parse_minor_version(ver: str) -> tuple[int, int]:
    parts = ver.split(".")
    if len(parts) != 2 or not all(p.isdigit() for p in parts):
        raise ValueError(f"invalid major.minor version '{ver}'")
    return (int(parts[0]), int(parts[1]))


def _git(repo: pathlib.Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
    )


def find_latest_release_tag(repo: pathlib.Path) -> str | None:
    proc = _git(repo, "tag", "--list", "v*")
    if proc.returncode != 0:
        return None
    candidates: list[tuple[tuple[int, int, int], str]] = []
    for line in proc.stdout.splitlines():
        tag = line.strip()
        m = TAG_RE.match(tag)
        if m:
            candidates.append(((int(m.group(1)), int(m.group(2)), int(m.group(3))), tag))
    if not candidates:
        return None
    candidates.sort()
    return candidates[-1][1]


def git_changed_files(repo: pathlib.Path, rev_range: str, pathspec: str | None = None) -> set[str]:
    args = ["diff", "--name-only", rev_range]
    if pathspec is not None:
        args.extend(["--", pathspec])
    proc = _git(repo, *args)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return {line.strip() for line in proc.stdout.splitlines() if line.strip()}


def git_list_tree(repo: pathlib.Path, ref: str, path: str) -> set[str]:
    proc = _git(repo, "ls-tree", "-r", "--name-only", ref, path)
    if proc.returncode != 0:
        return set()
    return {line.strip() for line in proc.stdout.splitlines() if line.strip()}


def git_read_json(repo: pathlib.Path, ref: str, rel_path: str) -> dict | None:
    proc = _git(repo, "show", f"{ref}:{rel_path}")
    if proc.returncode != 0:
        return None
    return json.loads(proc.stdout)


def _is_changelog_trigger(path: str) -> bool:
    return (
        path == "SPEC.md"
        or path == "EXTENSIONS.md"
        or path == "ORACLE.md"
        or path.startswith("profiles/")
        or path.startswith("schemas/")
        or path.startswith("conformance/")
        or path.startswith("src/verifiedmark/")
    )


def evaluate_policy(
    *,
    head_versions: dict,
    tag_name: str | None,
    tag_versions: dict | None,
    tag_schema_files: set[str],
    schema_files_modified_since_tag: set[str],
    pr_changed_files: set[str] | None,
    allow_editorial: bool = False,
) -> list[str]:
    """Pure policy evaluator returning a list of violation messages (empty == pass)."""
    errors: list[str] = []

    # 1. Published JSON Schemas are strictly immutable once tagged.
    if tag_name is not None:
        mutated_frozen_schemas = sorted(tag_schema_files & schema_files_modified_since_tag)
        for sfile in mutated_frozen_schemas:
            errors.append(
                f"published schema '{sfile}' existed at release tag '{tag_name}' and MUST NOT be modified; "
                f"add a new versioned schema file (e.g. '*.vX.(Y+1).schema.json') and update versions.json instead."
            )

    if pr_changed_files is None:
        return errors

    # 2. Changelog requirement for normative/code PRs.
    if any(_is_changelog_trigger(p) for p in pr_changed_files) and "CHANGELOG.md" not in pr_changed_files:
        errors.append(
            "PR modifies specification, profile, schema, conformance, or parser files without updating CHANGELOG.md."
        )

    if tag_name is None or tag_versions is None:
        return errors

    # 3. Core frozen-version guard.
    core_touched = any(
        p == "SPEC.md" or p.startswith("conformance/valid/") or p.startswith("conformance/invalid/")
        for p in pr_changed_files
    )
    if core_touched:
        tag_core_ver = tag_versions["core"]["version"]
        head_core_ver = head_versions["core"]["version"]
        if parse_minor_version(head_core_ver) < parse_minor_version(tag_core_ver):
            errors.append(f"versions.json: core.version regressed from '{tag_core_ver}' to '{head_core_ver}'.")
        elif head_core_ver == tag_core_ver and tag_versions["core"].get("status", "frozen") == "frozen":
            if not allow_editorial:
                errors.append(
                    f"Core specification or Core conformance fixtures changed while verifiedmark-core/{tag_core_ver} "
                    f"is frozen at tag '{tag_name}'. Either bump core.version in versions.json (with status='draft') "
                    f"for a normative change, or apply the 'editorial' PR label for a non-normative fix."
                )

    # 4. Per-profile frozen-version guard (profiles version independently from Core).
    tag_profiles = tag_versions.get("profiles", {})
    head_profiles = head_versions.get("profiles", {})
    for pname, tag_pinfo in tag_profiles.items():
        pspec = tag_pinfo.get("spec", f"profiles/{pname}.md")
        fixture_dirs = (f"conformance/profiles/{pname}/", f"conformance/profile-invalid/{pname}/")
        verdicts = f"conformance/{pname}-verdicts.json"
        profile_touched = any(
            p in (pspec, verdicts) or p.startswith(fixture_dirs) for p in pr_changed_files
        )
        if not profile_touched:
            continue
        if pname not in head_profiles:
            errors.append(f"versions.json: previously released profile '{pname}' was removed.")
            continue
        tag_pver = tag_pinfo["version"]
        head_pver = head_profiles[pname]["version"]
        if parse_minor_version(head_pver) < parse_minor_version(tag_pver):
            errors.append(
                f"versions.json: profiles.{pname}.version regressed from '{tag_pver}' to '{head_pver}'."
            )
        elif head_pver == tag_pver and tag_pinfo.get("status", "frozen") == "frozen":
            if not allow_editorial:
                errors.append(
                        f"Profile '{pname}' ({pspec} or its conformance fixtures) changed while "
                    f"{tag_pinfo['id']} is frozen at tag '{tag_name}'. Either bump profiles.{pname}.version "
                    f"in versions.json (with status='draft') for a normative profile change, or apply the "
                    f"'editorial' PR label for a non-normative fix."
                )

    # 5. Monotonic schema version check.
    tag_schemas = tag_versions.get("schemas", {})
    head_schemas = head_versions.get("schemas", {})
    for sname, tag_sinfo in tag_schemas.items():
        if sname not in head_schemas:
            errors.append(f"versions.json: previously released schema '{sname}' was removed.")
            continue
        if parse_minor_version(head_schemas[sname]["version"]) < parse_minor_version(tag_sinfo["version"]):
            errors.append(
                f"versions.json: schemas.{sname}.version regressed from "
                f"'{tag_sinfo['version']}' to '{head_schemas[sname]['version']}'."
            )

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Enforce VerifiedMark spec/profile/schema versioning policy.")
    parser.add_argument("--repo", type=pathlib.Path, default=ROOT, help="Path to git repository root.")
    parser.add_argument(
        "--base-ref",
        default=None,
        help="Git base ref for PR diff checks (e.g. origin/main).",
    )
    parser.add_argument(
        "--allow-editorial",
        action="store_true",
        help="Allow non-normative editorial changes against a frozen spec/profile version.",
    )
    args = parser.parse_args(argv)
    repo = args.repo.resolve()

    versions_path = repo / "versions.json"
    if not versions_path.is_file():
        print("ERROR: missing versions.json", file=sys.stderr)
        return 1
    head_versions = json.loads(versions_path.read_text(encoding="utf-8"))

    latest_tag = find_latest_release_tag(repo)
    tag_versions: dict | None = None
    tag_schema_files: set[str] = set()
    schema_files_modified_since_tag: set[str] = set()

    if latest_tag is not None:
        tag_versions = git_read_json(repo, latest_tag, "versions.json")
        tag_schema_files = {
            p for p in git_list_tree(repo, latest_tag, "schemas") if p.endswith(".schema.json")
        }
        schema_files_modified_since_tag = git_changed_files(repo, f"{latest_tag}..HEAD", "schemas")

    pr_changed_files: set[str] | None = None
    if args.base_ref:
        pr_changed_files = git_changed_files(repo, f"{args.base_ref}...HEAD")

    errors = evaluate_policy(
        head_versions=head_versions,
        tag_name=latest_tag,
        tag_versions=tag_versions,
        tag_schema_files=tag_schema_files,
        schema_files_modified_since_tag=schema_files_modified_since_tag,
        pr_changed_files=pr_changed_files,
        allow_editorial=args.allow_editorial,
    )

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if latest_tag is None:
        print(f"version policy ok: no release tag yet (release={head_versions.get('release')}).")
    else:
        mode = f"PR vs {args.base_ref}" if args.base_ref else "branch"
        print(f"version policy ok ({mode}, latest frozen tag={latest_tag}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
