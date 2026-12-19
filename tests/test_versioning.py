"""Unit tests for VerifiedMark version-policy and conformance-parity enforcement."""

from __future__ import annotations

import copy
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load_module(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


POLICY = _load_module("check_version_policy", ROOT / "scripts/check-version-policy.py")
VALIDATOR = _load_module("validate_conformance", ROOT / "scripts/validate-conformance.py")


class VersionPolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base_versions = json.loads((ROOT / "versions.json").read_text(encoding="utf-8"))
        self.tag_schemas = {
            "schemas/ast.v0.1.schema.json",
            "schemas/verify-report.v0.1.schema.json",
            "schemas/oracle-mcp.v0.1.schema.json",
        }
        self.v01_versions = copy.deepcopy(self.base_versions)
        self.v01_versions["release"] = "0.1.0"
        self.v01_versions["core"]["version"] = "0.1"
        self.v01_versions["core"]["id"] = "verifiedmark-core/0.1"
        self.v01_versions["core"]["status"] = "frozen"
        for s in self.v01_versions["schemas"].values():
            s["version"] = "0.1"
            s["id"] = s["id"].replace("/0.2", "/0.1")
            s["status"] = "frozen"
            s["file"] = s["file"].replace(".v0.2.", ".v0.1.")
        for p in self.v01_versions["profiles"].values():
            p["version"] = "0.1"
            p["id"] = p["id"].replace("/0.2", "/0.1")
            p["core_baseline"] = "verifiedmark-core/0.1"
            p["status"] = "frozen"

    def test_current_repo_passes_version_sync_and_doc_parity(self) -> None:
        manifest, errors = VALIDATOR.check_versions_and_parity(ROOT)
        self.assertEqual(errors, [])
        self.assertIn("rust", manifest["profiles"])
        self.assertEqual(manifest["profiles"]["rust"]["id"], "verifiedmark-rust/0.3")

    def test_rejects_mutating_published_schema_even_with_editorial_label(self) -> None:
        errs = POLICY.evaluate_policy(
            head_versions=self.v01_versions,
            tag_name="v0.1.0",
            tag_versions=self.v01_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag={"schemas/ast.v0.1.schema.json"},
            pr_changed_files={"schemas/ast.v0.1.schema.json", "CHANGELOG.md"},
            allow_editorial=True,
        )
        self.assertTrue(any("MUST NOT be modified" in e for e in errs), errs)

    def test_allows_adding_new_versioned_schema_file(self) -> None:
        head = copy.deepcopy(self.v01_versions)
        head["schemas"]["ast"]["version"] = "0.2"
        head["schemas"]["ast"]["id"] = "verifiedmark-ast/0.2"
        head["schemas"]["ast"]["status"] = "draft"
        head["schemas"]["ast"]["file"] = "schemas/ast.v0.2.schema.json"
        errs = POLICY.evaluate_policy(
            head_versions=head,
            tag_name="v0.1.0",
            tag_versions=self.v01_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag={"schemas/ast.v0.2.schema.json"},
            pr_changed_files={"schemas/ast.v0.2.schema.json", "versions.json", "CHANGELOG.md"},
            allow_editorial=False,
        )
        self.assertEqual(errs, [])

    def test_rejects_normative_core_change_without_version_bump(self) -> None:
        errs = POLICY.evaluate_policy(
            head_versions=self.v01_versions,
            tag_name="v0.1.0",
            tag_versions=self.v01_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag=set(),
            pr_changed_files={"SPEC.md", "CHANGELOG.md"},
            allow_editorial=False,
        )
        self.assertTrue(any("verifiedmark-core/0.1" in e and "frozen" in e for e in errs), errs)

    def test_allows_editorial_core_change_with_editorial_label(self) -> None:
        errs = POLICY.evaluate_policy(
            head_versions=self.v01_versions,
            tag_name="v0.1.0",
            tag_versions=self.v01_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag=set(),
            pr_changed_files={"SPEC.md", "CHANGELOG.md"},
            allow_editorial=True,
        )
        self.assertEqual(errs, [])

    def test_allows_core_bump_to_0_2_draft(self) -> None:
        head = copy.deepcopy(self.v01_versions)
        head["core"]["version"] = "0.2"
        head["core"]["id"] = "verifiedmark-core/0.2"
        head["core"]["status"] = "draft"
        errs = POLICY.evaluate_policy(
            head_versions=head,
            tag_name="v0.1.0",
            tag_versions=self.v01_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag=set(),
            pr_changed_files={"SPEC.md", "conformance/valid/09_new.v.md", "versions.json", "CHANGELOG.md"},
            allow_editorial=False,
        )
        self.assertEqual(errs, [])

    def test_profile_versions_independently_from_core(self) -> None:
        # Changing profiles/rust.md without bumping rust version fails...
        errs_fail = POLICY.evaluate_policy(
            head_versions=self.v01_versions,
            tag_name="v0.1.0",
            tag_versions=self.v01_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag=set(),
            pr_changed_files={"profiles/rust.md", "CHANGELOG.md"},
            allow_editorial=False,
        )
        self.assertTrue(any("Profile 'rust'" in e for e in errs_fail), errs_fail)

        # ...while bumping only profiles.rust to 0.2 passes without touching Core or other profiles.
        head = copy.deepcopy(self.v01_versions)
        head["profiles"]["rust"]["version"] = "0.2"
        head["profiles"]["rust"]["id"] = "verifiedmark-rust/0.2"
        head["profiles"]["rust"]["status"] = "draft"
        errs_ok = POLICY.evaluate_policy(
            head_versions=head,
            tag_name="v0.1.0",
            tag_versions=self.v01_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag=set(),
            pr_changed_files={"profiles/rust.md", "versions.json", "CHANGELOG.md"},
            allow_editorial=False,
        )
        self.assertEqual(errs_ok, [])

    def test_requires_changelog_update_for_spec_or_parser_prs(self) -> None:
        errs = POLICY.evaluate_policy(
            head_versions=self.base_versions,
            tag_name=None,
            tag_versions=None,
            tag_schema_files=set(),
            schema_files_modified_since_tag=set(),
            pr_changed_files={"src/verifiedmark/parser.py"},
            allow_editorial=False,
        )
        self.assertTrue(any("CHANGELOG.md" in e for e in errs), errs)

    def test_frozen_python_profile_protects_negative_fixtures_and_verdicts(self) -> None:
        for path in (
            "conformance/profile-invalid/python/08_mangled_name.py",
            "conformance/python-verdicts.json",
        ):
            with self.subTest(path=path):
                errors = POLICY.evaluate_policy(
                    head_versions=self.v01_versions,
                    tag_name="v0.1.0",
                    tag_versions=self.v01_versions,
                    tag_schema_files=self.tag_schemas,
                    schema_files_modified_since_tag=set(),
                    pr_changed_files={path, "CHANGELOG.md"},
                )
                self.assertTrue(any("Profile 'python'" in error for error in errors), errors)

    def test_allows_refining_and_freezing_draft_profile_at_same_version(self) -> None:
        tag_versions = copy.deepcopy(self.v01_versions)
        tag_versions["profiles"]["go"]["status"] = "draft"
        head_versions = copy.deepcopy(tag_versions)
        head_versions["profiles"]["go"]["status"] = "frozen"
        errors = POLICY.evaluate_policy(
            head_versions=head_versions,
            tag_name="v0.2.3",
            tag_versions=tag_versions,
            tag_schema_files=self.tag_schemas,
            schema_files_modified_since_tag=set(),
            pr_changed_files={"profiles/go.md", "conformance/go-verdicts.json", "versions.json", "CHANGELOG.md"},
            allow_editorial=False,
        )
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
