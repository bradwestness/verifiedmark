"""Unit and conformance tests for the zero-dependency reference `verifiedmark` package."""

from __future__ import annotations

import io
import json
import pathlib
import unittest

from verifiedmark import (
    AST_SCHEMA_VERSION,
    REPORT_SCHEMA_VERSION,
    __version__,
    ParseError,
    infer_profile_from_path,
    parse_document,
    parse_spec,
    validate_report,
)
from verifiedmark.cli import run_check, run_parse, run_validate_report

ROOT = pathlib.Path(__file__).resolve().parent.parent


class VerifiedMarkParserTests(unittest.TestCase):
    def test_all_official_valid_core_fixtures_parse_with_rich_ast(self) -> None:
        valid_files = sorted((ROOT / "conformance/valid").glob("*.v.md"))
        self.assertGreaterEqual(len(valid_files), 6)
        for path in valid_files:
            with self.subTest(fixture=path.name):
                spec = parse_spec(path.read_text(encoding="utf-8"), spec_path=path.name)
                self.assertTrue(spec.name)
                ast_dict = spec.to_dict()
                self.assertEqual(ast_dict["name"], spec.name)

        counter = parse_spec((ROOT / "conformance/valid/02_invariants_and_fuzz.v.md").read_text(encoding="utf-8"))
        self.assertEqual(counter.document_kind, "behavior")
        self.assertEqual(counter.limits.overflow, "checked")
        self.assertEqual(len(counter.constants), 1)
        self.assertEqual(counter.constants[0].name, "MAX_COUNT")
        self.assertEqual(counter.constants[0].raw_value, "1000")
        self.assertEqual(len(counter.invariants), 1)
        self.assertEqual(counter.invariants[0].type_name, "Counter")
        self.assertEqual(len(counter.functions[0].fuzz), 1)
        self.assertEqual(counter.functions[0].fuzz[0].runs, 25)
        self.assertEqual(len(counter.functions[0].fuzz[0].generators), 2)

        lifecycle = parse_spec(
            (ROOT / "conformance/valid/03_state_machine_and_sequence.v.md").read_text(encoding="utf-8")
        )
        self.assertEqual(len(lifecycle.state_machines), 1)
        self.assertEqual(lifecycle.state_machines[0].target_method, "step_order")
        self.assertEqual(lifecycle.state_machines[0].terminal_check, "is_terminal")
        self.assertEqual(len(lifecycle.sequences), 1)
        self.assertEqual(lifecycle.sequences[0].label, "happy-path fulfillment")

        neg = parse_spec((ROOT / "conformance/valid/04_negative_test_suite.v.md").read_text(encoding="utf-8"))
        self.assertEqual(neg.document_kind, "tests")
        self.assertIsNotNull(neg.expect_failure)
        assert neg.expect_failure is not None
        self.assertEqual(neg.expect_failure.stage, "proof")
        self.assertEqual(neg.expect_failure.contains, "can_refund")

        iface = parse_spec((ROOT / "conformance/valid/05_interface_and_scenarios.v.md").read_text(encoding="utf-8"))
        self.assertEqual(iface.document_kind, "interface")
        self.assertEqual(len(iface.functions), 1)

        svc = parse_spec((ROOT / "conformance/valid/06_stateful_scenarios.v.md").read_text(encoding="utf-8"))
        self.assertEqual(len(svc.functions[0].scenarios), 1)
        self.assertEqual(len(svc.functions[0].scenarios[0].steps), 8)

    def test_all_official_invalid_core_fixtures_are_rejected(self) -> None:
        invalid_files = sorted((ROOT / "conformance/invalid").glob("*.v.md"))
        self.assertGreaterEqual(len(invalid_files), 9)
        for path in invalid_files:
            with self.subTest(fixture=path.name):
                with self.assertRaises(ParseError):
                    parse_spec(path.read_text(encoding="utf-8"), spec_path=path.name)

    def test_profile_fixtures_parse_with_matching_profile(self) -> None:
        for profile in ("wasm", "dotnet", "rust"):
            for path in sorted((ROOT / "conformance/profiles" / profile).glob("*.v.md")):
                with self.subTest(profile=profile, fixture=path.name):
                    self.assertEqual(infer_profile_from_path(path.name), profile)
                    spec = parse_spec(path.read_text(encoding="utf-8"), profile=profile)
                    self.assertTrue(spec.name)

    def test_bom_case_fences_simulate_and_bindings(self) -> None:
        markdown = (
            "\ufeff# Demo/Full\n\n"
            "## Permissions\n- Allow: `alloc, io`\n- Deny: `net`\n\n"
            "## Bindings\n- `payments/gateway` = `payments/stub`\n\n"
            "## Behavior\n\n"
            "### `echo(s: string) -> int`\n"
            "- Returns `result >= 0`\n\n"
            "#### Case: indented fence\n"
            "- `s`:\n"
            "```text\n  line1\n    line2\n```\n"
            "- `returns`: `@file(\"fixtures/out.txt\")`\n\n"
            "#### Simulate (10 seeds, seed_start: 42)\n"
            "- `echo(\"ok\") >= 0`\n"
        )
        spec = parse_spec(markdown)
        self.assertEqual(spec.permissions.mode, "allow")
        self.assertEqual(spec.permissions.capabilities, ["alloc", "io"])
        self.assertEqual(spec.permissions.denied, ["net"])
        self.assertEqual(len(spec.bindings), 1)
        self.assertEqual(spec.bindings[0].interface, "payments/gateway")
        self.assertEqual(spec.functions[0].contracts[0].expression, "result >= 0")
        self.assertEqual(spec.functions[0].cases[0].bindings["s"], "  line1\n    line2")
        self.assertEqual(spec.functions[0].simulate[0].seeds, 10)
        self.assertEqual(spec.functions[0].simulate[0].seed_start, 42)

    def test_rejects_malformed_fuzz_expect_failure_and_tilde_fence(self) -> None:
        self.assertFalse(parse_document("# A\n\n## Expect Failure\n- Contains: `foo`\n").passed)
        self.assertFalse(
            parse_document("# A\n\n## Behavior\n### `f(x: int) -> int`\n#### Fuzz (0 runs, `x`: int(0..=1))\n- `f(x) == 0`\n").passed
        )
        self.assertFalse(
            parse_document("# A\n\n## Behavior\n### `f(x: int) -> int`\n#### Fuzz (5 runs, `x`: int(0..=1))\n").passed
        )
        self.assertFalse(parse_document("# A\n\n~~~\nunclosed\n").passed)

    def assertIsNotNull(self, obj: object) -> None:
        self.assertIsNotNone(obj)


class VerifiedMarkCliAndReportTests(unittest.TestCase):
    def test_cli_check_json_emits_schema_valid_report(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        code = run_check([str(ROOT / "conformance/valid")], profile="core", as_json=True, out=out, err=err)
        self.assertEqual(code, 0)
        report = json.loads(out.getvalue())
        self.assertEqual(report["schema_version"], REPORT_SCHEMA_VERSION)
        self.assertTrue(report["passed"])
        self.assertEqual(report["stage"], "ok")
        self.assertEqual(validate_report(report), [])

        bad_out = io.StringIO()
        bad_err = io.StringIO()
        bad_code = run_check(
            [str(ROOT / "conformance/invalid/07_result_constant_shadow.v.md")],
            profile="core",
            as_json=True,
            out=bad_out,
            err=bad_err,
        )
        self.assertEqual(bad_code, 1)
        bad_report = json.loads(bad_out.getvalue())
        self.assertFalse(bad_report["passed"])
        self.assertEqual(bad_report["stage"], "parse")
        self.assertEqual(validate_report(bad_report), [])

    def test_cli_check_auto_detects_profiles_and_ignores_plain_markdown(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        code = run_check(
            [str(ROOT / "conformance/valid"), str(ROOT / "conformance/profiles")],
            profile="auto",
            as_json=True,
            out=out,
            err=err,
        )
        self.assertEqual(code, 0, err.getvalue())
        report = json.loads(out.getvalue())
        self.assertTrue(report["passed"])
        expected = sum(
            1
            for directory in ("valid", "profiles")
            for path in (ROOT / "conformance" / directory).rglob("*.v.md")
            if path.is_file()
        )
        self.assertEqual(report["summary"]["specs_checked"], expected)
        self.assertEqual(report["tool"]["version"], __version__)

        wasm_out = io.StringIO()
        wasm_code = run_check(
            [str(ROOT / "conformance/profiles/wasm")],
            profile="auto",
            as_json=True,
            out=wasm_out,
            err=io.StringIO(),
        )
        self.assertEqual(wasm_code, 0)
        self.assertEqual(json.loads(wasm_out.getvalue())["profile"], "verifiedmark-wasm/0.5")

        python_out = io.StringIO()
        self.assertEqual(
            run_check(
                [str(ROOT / "conformance/profiles/python")],
                profile="auto",
                as_json=True,
                out=python_out,
                err=io.StringIO(),
            ),
            0,
        )
        self.assertEqual(json.loads(python_out.getvalue())["profile"], "verifiedmark-python/0.4")

        typescript_out = io.StringIO()
        self.assertEqual(
            run_check(
                [str(ROOT / "conformance/profiles/typescript")],
                profile="auto",
                as_json=True,
                out=typescript_out,
                err=io.StringIO(),
            ),
            0,
        )
        self.assertEqual(json.loads(typescript_out.getvalue())["profile"], "verifiedmark-ts/0.4")

        # Scanning docs/ ignores plain *.md documentation files.
        docs_out = io.StringIO()
        docs_code = run_check([str(ROOT / "docs")], profile="auto", as_json=True, out=docs_out, err=io.StringIO())
        self.assertEqual(docs_code, 0)
        self.assertEqual(json.loads(docs_out.getvalue())["summary"]["specs_checked"], 0)

    def test_cli_parse_detects_go_profile_and_defaults_to_checked_overflow(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        fixture = ROOT / "conformance/profiles/go/01_value.go.v.md"
        code = run_parse(str(fixture), profile="auto", out=out, err=err)
        self.assertEqual(code, 0, err.getvalue())
        payload = json.loads(out.getvalue())
        self.assertEqual(payload["profile"], "verifiedmark-go/0.4")
        self.assertEqual(payload["spec"]["limits"]["overflow"], "checked")

    def test_cli_parse_emits_ast_json_and_handles_stdin(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        src = (ROOT / "conformance/profiles/dotnet/02_nullable_and_bitvec.cs.v.md").read_text(encoding="utf-8")
        code = run_parse("-", profile="dotnet", out=out, err=err, stdin=io.StringIO(src))
        self.assertEqual(code, 0)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload["schema_version"], AST_SCHEMA_VERSION)
        self.assertTrue(payload["passed"])
        self.assertEqual(payload["profile"], "verifiedmark-dotnet/0.5")
        self.assertEqual(payload["spec"]["name"], "Inventory/CapRules")
        self.assertEqual(payload["spec"]["limits"]["overflow"], "bv")

        file_out = io.StringIO()
        file_code = run_parse(
            str(ROOT / "conformance/profiles/wasm/01_http_route_and_limits.wasm.v.md"),
            profile="auto",
            out=file_out,
            err=io.StringIO(),
        )
        self.assertEqual(file_code, 0)
        self.assertEqual(json.loads(file_out.getvalue())["profile"], "verifiedmark-wasm/0.5")

    def test_cli_validate_report(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        self.assertEqual(
            run_validate_report(str(ROOT / "conformance/reports/valid_counterexample.json"), out=out, err=err),
            0,
        )
        self.assertEqual(
            run_validate_report(str(ROOT / "conformance/reports/invalid_missing_passed.json"), out=out, err=err),
            1,
        )

    def test_canonical_permissions_and_strict_directive_validation(self) -> None:
        doc = parse_spec(
            "# Demo/Perms\n\n"
            "## Permissions\n"
            "- Allow: `clock`\n"
            "- Deny: `net`, `fs`\n\n"
            "## Limits\n"
            "- Overflow: unbounded\n\n"
            "## Behavior\n\n"
            "### `ok() -> bool`\n"
            "- Returns `result == true`\n"
        )
        self.assertEqual(doc.permissions.mode, "allow")
        self.assertEqual(doc.permissions.capabilities, ["clock"])
        self.assertEqual(doc.permissions.denied, ["net", "fs"])
        self.assertEqual(doc.limits.overflow, "unbounded")

        for bad in (
            "# Bad/EmptyPerm\n## Permissions\n- Only: ``\n## Behavior\n### `ok() -> bool`\n- Returns `result == true`\n",
            "# Bad/DupOnly\n## Permissions\n- Only: `pure`\n- Only: `clock`\n## Behavior\n### `ok() -> bool`\n- Returns `result == true`\n",
            "# Bad/MixAllowOnly\n## Permissions\n- Allow: `clock`\n- Only: `pure`\n## Behavior\n### `ok() -> bool`\n- Returns `result == true`\n",
            "# Bad/AllowsAlias\n## Permissions\n- Allows: `clock`\n",
            "# Bad/ForbidAlias\n## Permissions\n- Forbid: `net`\n",
            "# Bad/CoreAuth\n## Permissions\n- Auth: `authenticated`\n",
            "# Bad/EmptyOverflow\n## Limits\n- Overflow: ``\n",
            "# Bad/OverflowInt\n## Limits\n- Overflow: int\n",
            "# Bad/OverflowWrapping\n## Limits\n- Overflow: wrapping\n",
            "# Bad/OverflowBv64\n## Limits\n- Overflow: bv64\n",
            "# Bad/SmtModeAlias\n## Limits\n- SMT mode: checked\n",
            "# Bad/WhenThenAlias\n## Behavior\n### `f(x: int) -> int`\n- When `x > 0`, then `result == x`\n",
            "# Bad/ThenInBehavior\n## Behavior\n### `f(x: int) -> int`\n- Then `>= 0`\n",
            "# Bad/StatesHeading\n## States\n```mermaid\nstateDiagram-v2\n  [*] --> A\n```\n",
            "# Bad/ConsoleAlias\n## Permissions\n- Only: `console`\n",
            "# Bad/UnknownCoreCap\n## Permissions\n- Only: `magic_cap`\n",
        ):
            res = parse_document(bad)
            self.assertFalse(res.passed, bad)

    def test_scenario_clock_simulate_prestate_and_profile_fault_directives(self) -> None:
        core_doc = parse_spec(
            (ROOT / "conformance/valid/08_clock_and_simulate.v.md").read_text(encoding="utf-8"),
            profile="core",
        )
        fn = core_doc.functions[0]
        self.assertEqual(len(fn.scenarios), 1)
        self.assertEqual(len(fn.scenarios[0].steps), 10)
        self.assertEqual(len(fn.simulate), 1)
        self.assertEqual(fn.simulate[0].seeds, 10)
        self.assertEqual(fn.simulate[0].seed_start, 100)
        self.assertEqual(len(fn.simulate[0].given), 2)
        self.assertEqual(fn.simulate[0].faults, [])
        self.assertEqual(fn.simulate[0].properties, ['validate_session("tok1") == "valid"'])
        sim_dict = fn.simulate[0].to_dict()
        self.assertIn("given", sim_dict)
        self.assertNotIn("faults", sim_dict)

        dotnet_doc = parse_spec(
            (ROOT / "conformance/profiles/dotnet/04_faultline_chaos_simulate.cs.v.md").read_text(encoding="utf-8"),
            profile="dotnet",
        )
        dotnet_sim = dotnet_doc.functions[0].simulate[0]
        self.assertEqual(dotnet_sim.seeds, 25)
        self.assertEqual(len(dotnet_sim.given), 2)
        self.assertEqual(len(dotnet_sim.faults), 3)
        self.assertIn("faults", dotnet_sim.to_dict())

        # Core must reject '- Fault' directives, seed= inside Simulate, bare Simulate, late Given, and int64 overflow.
        for bad in (
            "# Bad/CoreFault\n## Behavior\n### `f() -> bool`\n#### Simulate (2 seeds)\n- Fault `http fail_rate = 0.1`\n- `f()`\n",
            "# Bad/CoreScenarioFault\n## Behavior\n### `f() -> bool`\n#### Scenario: bad\n- Fault `fs disk_full = true`\n- When `f()`\n",
            "# Bad/SimSeedGiven\n## Behavior\n### `f() -> bool`\n#### Simulate (2 seeds)\n- Given `seed = 42`\n- `f()`\n",
            "# Bad/SimLateGiven\n## Behavior\n### `f() -> bool`\n#### Simulate (2 seeds)\n- `f()`\n- Given `clock = \"2026-01-01T00:00:00Z\"`\n",
            "# Bad/SimBare\n## Behavior\n### `f() -> bool`\n#### Simulate\n- `f()`\n",
            "# Bad/SimOverflow\n## Behavior\n### `f() -> bool`\n#### Simulate (5 seeds, seed_start: 9223372036854775807)\n- `f()`\n",
            "# Bad/SimUnquotedProp\n## Behavior\n### `f() -> bool`\n#### Simulate (1 seed)\n- f()\n",
        ):
            res = parse_document(bad, profile="core")
            self.assertFalse(res.passed, bad)

    def test_v02_implements_imports_result_scope_and_string_predicates(self) -> None:
        doc = parse_spec(
            (ROOT / "conformance/valid/10_implements_and_imports.v.md").read_text(encoding="utf-8"),
            profile="core",
        )
        self.assertEqual(len(doc.implements), 2)
        self.assertEqual(doc.implements[0].target, "CappedFlatDiscount")
        self.assertEqual(doc.implements[0].interface, "commerce/discount_policy")
        self.assertEqual(len(doc.imports), 2)
        self.assertEqual(doc.imports[0].alias, "pricing")
        self.assertEqual(doc.imports[0].path, "../rust-core/src/pricing.rs.v.md")
        self.assertIsNone(doc.imports[1].alias)
        self.assertEqual(doc.imports[1].allow, ["pure"])
        ast_dict = doc.to_dict()
        self.assertEqual(len(ast_dict["implements"]), 2)
        self.assertEqual(len(ast_dict["imports"]), 2)

        # Bare `result` in Given/When is rejected, while `result` inside a string literal or field access is allowed.
        self.assertFalse(
            parse_document("# Bad\n## Behavior\n### `f(x: int) -> int`\n- Given `result > 0`\n").passed
        )
        self.assertTrue(
            parse_document('# Ok\n## Behavior\n### `f(s: string) -> bool`\n- When `contains(s, "result")`, returns `result == true`\n').passed
        )
        self.assertTrue(
            parse_document("# Ok2\n## Behavior\n### `f(r: Resp) -> bool`\n- When `r.result > 0`, returns `result == true`\n").passed
        )

        # Module-level ## Implements without target prefix
        mod_imp = parse_spec("# Mod\n## Implements\n- `payments/gateway`\n## Behavior\n### `ok() -> bool`\n- Returns `result == true`\n")
        self.assertEqual(len(mod_imp.implements), 1)
        self.assertIsNone(mod_imp.implements[0].target)
        self.assertEqual(mod_imp.implements[0].interface, "payments/gateway")

    def test_v03_fuzz_endpoint_counts_and_frozen_profile_compatibility(self) -> None:
        valid_fuzz = parse_spec(
            (ROOT / "conformance/valid/11_fuzz_endpoint_counts.v.md").read_text(encoding="utf-8"),
            profile="core",
        )
        self.assertEqual(len(valid_fuzz.functions[0].fuzz), 2)

        varying = (ROOT / "conformance/invalid/24_fuzz_one_run_varying.v.md").read_text(encoding="utf-8")
        for prof in ("core", "wasm", "dotnet", "rust", "python", "go", "typescript"):
            self.assertFalse(parse_document(varying, profile=prof).passed, prof)

    def test_v03_deterministic_execution_and_federation_evidence(self) -> None:
        doc = parse_spec(
            (ROOT / "conformance/valid/12_deterministic_execution_v03.v.md").read_text(encoding="utf-8"),
            profile="core",
        )
        sim = doc.functions[0].simulate[0]
        self.assertEqual(len(sim.bindings), 1)
        self.assertEqual(sim.bindings[0].name, "ok")
        self.assertEqual(sim.bindings[0].expression, "dispatch(1)")
        self.assertIn("bindings", sim.to_dict())

        seq = doc.sequences[0]
        self.assertEqual([(p.alias, p.target) for p in seq.participants], [
            ("Client", None),
            ("Gateway", "checkout/gateway"),
            ("Ledger", "billing/ledger"),
        ])

        v03_report = json.loads(
            (ROOT / "conformance/reports/valid_v03_federation_evidence.json").read_text(encoding="utf-8")
        )
        self.assertEqual(validate_report(v03_report), [])

        bad_v03 = json.loads(
            (ROOT / "conformance/reports/invalid_v03_bad_evidence_digest.json").read_text(encoding="utf-8")
        )
        self.assertTrue(validate_report(bad_v03))

        # v0.2 reports reject v0.3-only `evidence` top-level field.
        v02_with_evidence = dict(v03_report)
        v02_with_evidence["schema_version"] = "verifiedmark-report/0.2"
        self.assertTrue(validate_report(v02_with_evidence))

        # Single-quoted URLs in HTTP request-count assertions are valid, and negative counts are rejected.
        self.assertTrue(
            parse_document(
                "# Net/Ping\n## Permissions\n- Allow: `http`\n## Behavior\n### `ping() -> bool`\n"
                "#### Scenario: ok\n- When `ping()`\n- Then `http GET 'https://api.example/p' was called 1 times in last call`\n"
            ).passed
        )
        self.assertFalse(
            parse_document(
                "# Net/Ping\n## Permissions\n- Allow: `http`\n## Behavior\n### `ping() -> bool`\n"
                "#### Scenario: bad\n- When `ping()`\n- Then `http GET 'https://api.example/p' was called -1 times`\n"
            ).passed
        )

        # Simulate `let` bindings must precede property bullets so ast.v0.3/0.4 preserves order unambiguously.
        self.assertFalse(
            parse_document(
                "# Sim/LateLet\n## Behavior\n### `roll() -> i64`\n#### Simulate (2 seeds)\n"
                "- `roll() >= 0`\n- `let v = roll()`\n- `v >= 0`\n"
            ).passed
        )

    def test_v04_proc_stdio_case_fields_scenarios_and_expect_failure(self) -> None:
        doc = parse_spec(
            (ROOT / "conformance/valid/13_core_v04_proc_stdio_cases_scenarios.v.md").read_text(encoding="utf-8"),
            profile="core",
        )
        self.assertIn("proc", doc.permissions.capabilities)
        self.assertEqual(len(doc.functions), 3)
        assert doc.functions[0].examples is not None
        self.assertEqual(doc.functions[0].examples.headers, ["args", "stdin", "returns", "stdout", "stderr"])
        self.assertIn("returns.ok", doc.functions[1].cases[0].bindings)
        self.assertIn("after breaker.state", doc.functions[1].cases[0].bindings)

        v04_report = json.loads(
            (ROOT / "conformance/reports/valid_v04_federation_evidence.json").read_text(encoding="utf-8")
        )
        self.assertEqual(validate_report(v04_report), [])

        for fixture in (
            "30_expect_failure_invalid_stage.v.md",
            "31_case_mixed_returns_and_field.v.md",
            "32_case_after_unknown_param.v.md",
            "33_scenario_bad_proc_count.v.md",
            "34_scenario_bad_http_response_status.v.md",
        ):
            with self.subTest(fixture=fixture):
                res = parse_document(
                    (ROOT / "conformance/invalid" / fixture).read_text(encoding="utf-8"),
                    spec_path=fixture,
                    profile="core",
                )
                self.assertFalse(res.passed, fixture)


    def test_v05_unchecked_balanced_bool_quantifiers_and_vacuity_reports(self) -> None:
        doc = parse_spec(
            (ROOT / "conformance/valid/14_core_v05_unchecked_quantifiers_and_vacuity.v.md").read_text(encoding="utf-8"),
            profile="core",
        )
        self.assertEqual(len(doc.functions), 4)
        self.assertIsNone(doc.functions[0].unchecked_reason)
        self.assertEqual(doc.functions[3].unchecked_reason, "legacy FFI bridge awaiting specification")
        self.assertEqual(doc.functions[3].to_dict()["unchecked_reason"], "legacy FFI bridge awaiting specification")

        v05_report = json.loads(
            (ROOT / "conformance/reports/valid_v05_vacuity_and_unchecked.json").read_text(encoding="utf-8")
        )
        self.assertEqual(validate_report(v05_report), [])

        bad_v05 = json.loads(
            (ROOT / "conformance/reports/invalid_v05_stub_checks_exceeds_total.json").read_text(encoding="utf-8")
        )
        self.assertTrue(validate_report(bad_v05))

        for fixture in (
            "35_silent_prose_export.v.md",
            "36_empty_unchecked_reason.v.md",
            "37_duplicate_unchecked.v.md",
            "38_unchecked_on_interface.v.md",
            "39_unbalanced_bool_examples.v.md",
            "40_invalid_permutation_arity.v.md",
        ):
            with self.subTest(fixture=fixture):
                res = parse_document(
                    (ROOT / "conformance/invalid" / fixture).read_text(encoding="utf-8"),
                    spec_path=fixture,
                    profile="core",
                )
                self.assertFalse(res.passed, fixture)


if __name__ == "__main__":
    unittest.main()
