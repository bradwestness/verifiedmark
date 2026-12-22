"""Zero-dependency reference parser for VerifiedMark Core v0.5."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from verifiedmark.model import (
    Diagnostic,
    SpecBinding,
    SpecCase,
    SpecConstant,
    SpecDocument,
    SpecExampleTable,
    SpecExpectFailure,
    SpecFunction,
    SpecFuzz,
    SpecImplements,
    SpecImport,
    SpecInvariant,
    SpecLimits,
    SpecPermissions,
    SpecScenario,
    SpecScenarioStep,
    SpecSequence,
    SpecSimulate,
    SpecStateMachine,
)
from verifiedmark.python_profile import parse_python_signature
from verifiedmark.report import VALID_STAGES
from verifiedmark.syntax import (
    SIM_SEED_CLAUSE_RE,
    TABLE_SEP_RE,
    contains_result_ident,
    detect_fence_open,
    find_unsafe_at_file_refs,
    fuzz_has_distinct_endpoints,
    parse_binding_bullet,
    parse_constant_bullet,
    parse_contract_bullet,
    parse_function_signature,
    parse_fuzz_heading,
    parse_implements_bullet,
    parse_import_bullet,
    parse_invariant_bullet,
    parse_sequence_participants,
    parse_simulate_heading,
    parse_simulate_let,
    parse_unchecked_bullet,
    split_table_row,
    unwrap_backticks,
    validate_case_binding,
    validate_contract_primitives,
    validate_scenario_given_clause,
    validate_scenario_then_clause,
)

CORE_H2 = frozenset(
    {
        "permissions",
        "constants",
        "invariants",
        "limits",
        "implements",
        "imports",
        "bindings",
        "behavior",
        "interface",
        "tests",
        "expect failure",
        "state machine",
        "topology",
    }
)

PROFILE_EXTRA_H2: dict[str, frozenset[str]] = {
    "core": frozenset(),
    "wasm": frozenset({"dependencies", "includes", "entrypoint", "routes"}),
    "dotnet": frozenset(),
    "rust": frozenset({"dependencies"}),
    "python": frozenset(),
    "go": frozenset(),
    "typescript": frozenset(),
}

CORE_CAPABILITIES = frozenset(
    {"pure", "alloc", "io", "clock", "rng", "async", "fs", "proc", "http", "db", "net"}
)

REMOVED_CAPABILITY_ALIASES = frozenset(
    {
        "none",
        "memory",
        "i/o",
        "console",
        "time",
        "random",
        "filesystem",
        "database",
        "network",
        "sockets",
    }
)

PROFILE_EXTRA_PERM_DIRECTIVES: dict[str, frozenset[str]] = {
    "core": frozenset(),
    "wasm": frozenset(),
    "dotnet": frozenset({"auth", "tenant"}),
    "rust": frozenset(),
    "python": frozenset(),
    "go": frozenset(),
    "typescript": frozenset(),
}

PROFILE_IDS: dict[str, str] = {
    "core": "verifiedmark-core/0.5",
    "wasm": "verifiedmark-wasm/0.5",
    "dotnet": "verifiedmark-dotnet/0.5",
    "rust": "verifiedmark-rust/0.5",
    "python": "verifiedmark-python/0.4",
    "go": "verifiedmark-go/0.4",
    "typescript": "verifiedmark-ts/0.4",
}

CORE_03_PROFILES = frozenset(PROFILE_IDS.keys())


def infer_profile_from_path(path: str | None) -> str:
    """Infer a VerifiedMark profile name from a specification filename suffix."""
    if not path:
        return "core"
    lower = path.lower()
    if lower.endswith(".cs.v.md"):
        return "dotnet"
    if lower.endswith(".rs.v.md"):
        return "rust"
    if lower.endswith(".py.v.md"):
        return "python"
    if lower.endswith(".go.v.md"):
        return "go"
    if lower.endswith((".ts.v.md", ".js.v.md")):
        return "typescript"
    if lower.endswith((".wasm.v.md", ".trn.v.md")):
        return "wasm"
    return "core"


class ParseError(ValueError):
    """Raised by parse_spec when a VerifiedMark document has parse diagnostics."""

    def __init__(self, diagnostics: list[Diagnostic]) -> None:
        self.diagnostics = diagnostics
        summary = "; ".join(
            f"line {d.line}: {d.message}" if d.line else d.message for d in diagnostics
        )
        super().__init__(summary)


@dataclass(frozen=True)
class ParseResult:
    spec: SpecDocument | None
    diagnostics: list[Diagnostic]

    @property
    def passed(self) -> bool:
        return not any(d.severity == "error" for d in self.diagnostics)


def profile_extra_h2(profile: str) -> frozenset[str]:
    """Return allowed extra H2 section headings for a named profile."""
    key = profile.strip().lower()
    if key not in PROFILE_EXTRA_H2:
        raise ValueError(f"Unknown profile '{profile}'. Expected one of: {', '.join(sorted(PROFILE_EXTRA_H2))}.")
    return PROFILE_EXTRA_H2[key]


def parse_document(
    text: str,
    *,
    spec_path: str | None = None,
    profile: str = "core",
    extra_h2: Iterable[str] | None = None,
) -> ParseResult:
    """Parse a VerifiedMark Core v0.3 specification, collecting all structural diagnostics."""
    allowed_h2 = set(CORE_H2) | set(profile_extra_h2(profile))
    if extra_h2 is not None:
        allowed_h2 |= {h.strip().lower() for h in extra_h2}
    return _SpecParser(
        text=text,
        spec_path=spec_path,
        allowed_h2=allowed_h2,
        profile=profile.strip().lower(),
    ).parse()


def parse_spec(
    text: str,
    *,
    spec_path: str | None = None,
    profile: str = "core",
    extra_h2: Iterable[str] | None = None,
) -> SpecDocument:
    """Parse a VerifiedMark Core v0.3 specification or raise ParseError."""
    res = parse_document(text, spec_path=spec_path, profile=profile, extra_h2=extra_h2)
    if not res.passed or res.spec is None:
        raise ParseError(res.diagnostics)
    return res.spec


class _SpecParser:
    def __init__(self, text: str, spec_path: str | None, allowed_h2: set[str], profile: str = "core") -> None:
        if text.startswith("\ufeff"):
            text = text[1:]
        self._lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        self._spec_path = spec_path
        self._allowed_h2 = allowed_h2
        self._profile = profile
        self._diagnostics: list[Diagnostic] = []

        self._name = ""
        self._description_lines: list[str] = []
        self._h1_count = 0
        self._seen_h2: set[str] = set()
        self._has_behavior = False
        self._has_interface = False
        self._has_tests = False

        self._section = ""
        self._section_raw = ""
        self._perm_mode = "unspecified"
        self._perm_caps: list[str] = []
        self._perm_denied: list[str] = []
        self._overflow = "checked" if profile == "go" else "unbounded"
        self._has_explicit_overflow = False
        self._limit_directives: dict[str, str] = {}
        self._constants: list[SpecConstant] = []
        self._seen_constants: set[str] = set()
        self._invariants: list[SpecInvariant] = []
        self._implements: list[SpecImplements] = []
        self._implements_line: int | None = None
        self._imports: list[SpecImport] = []
        self._bindings: list[SpecBinding] = []
        self._seen_binding_interfaces: set[str] = set()
        self._functions: list[SpecFunction] = []
        self._state_machines: list[SpecStateMachine] = []
        self._sequences: list[SpecSequence] = []
        self._topology: str | None = None
        self._expect_stage: str | None = None
        self._expect_contains: str | None = None
        self._has_expect_section = False
        self._profile_sections: dict[str, list[str]] = {}

        self._cur_fn: SpecFunction | None = None
        self._cur_sub = ""
        self._cur_case: SpecCase | None = None
        self._pending_case_key: str | None = None
        self._cur_scenario: SpecScenario | None = None
        self._cur_fuzz: SpecFuzz | None = None
        self._single_run_fuzz: list[tuple[SpecFuzz, int, str]] = []
        self._cur_sim: SpecSimulate | None = None
        self._cur_sim_bindings: set[str] = set()
        self._cur_fsm_meta: dict[str, str | None] = {}
        self._cur_seq_label = ""
        self._cur_seq_seed: int | None = None
        self._expecting_table_sep = False
        self._cur_table: SpecExampleTable | None = None

    def _err(self, message: str, line: int | None = None, target: str | None = None) -> None:
        self._diagnostics.append(
            Diagnostic(stage="parse", message=message, spec=self._spec_path, target=target, line=line)
        )

    def parse(self) -> ParseResult:
        in_fence = False
        fence_char = ""
        fence_len = 0
        fence_info = ""
        fence_start = 0
        fence_buf: list[str] = []

        for idx, raw in enumerate(self._lines, start=1):
            stripped = raw.strip()
            if in_fence:
                if stripped and set(stripped) == {fence_char} and len(stripped) >= fence_len:
                    self._handle_fence_block(fence_info, "\n".join(fence_buf))
                    in_fence = False
                    fence_buf = []
                else:
                    fence_buf.append(raw)
                continue

            fence = detect_fence_open(stripped)
            if fence is not None:
                fence_char, fence_len, fence_info = fence
                in_fence = True
                fence_start = idx
                fence_buf = []
                continue

            for bad_ref in find_unsafe_at_file_refs(stripped):
                self._err(f"unsafe @file fixture path '{bad_ref}'", line=idx)
            self._process_line(stripped, idx)

        if in_fence:
            self._err("unclosed fenced code block", line=fence_start)

        self._finalize_document()
        if any(d.severity == "error" for d in self._diagnostics):
            return ParseResult(spec=None, diagnostics=self._diagnostics)

        kind = (
            "behavior"
            if self._has_behavior
            else "interface"
            if self._has_interface
            else "tests"
            if self._has_tests
            else "manifest"
        )
        doc = SpecDocument(
            name=self._name,
            description="\n".join(self._description_lines).strip(),
            document_kind=kind,
            permissions=SpecPermissions(self._perm_mode, self._perm_caps, self._perm_denied),
            limits=SpecLimits(self._overflow, self._limit_directives),
            constants=self._constants,
            invariants=self._invariants,
            implements=self._implements,
            imports=self._imports,
            bindings=self._bindings,
            functions=self._functions,
            state_machines=self._state_machines,
            sequences=self._sequences,
            topology=self._topology,
            expect_failure=(
                SpecExpectFailure(self._expect_stage, self._expect_contains)
                if self._expect_stage is not None
                else None
            ),
            profile_sections=self._profile_sections,
        )
        return ParseResult(spec=doc, diagnostics=self._diagnostics)

    def _handle_fence_block(self, info: str, content: str) -> None:
        lang = info.split(None, 1)[0].lower() if info else ""
        if self._cur_sub == "case" and self._cur_case is not None and self._pending_case_key:
            self._cur_case.bindings[self._pending_case_key] = content
            self._pending_case_key = None
            return
        if lang != "mermaid":
            return
        if self._cur_sub == "fsm" or self._section == "state machine":
            target = (
                self._cur_fn.name
                if self._cur_sub == "fsm" and self._cur_fn is not None
                else self._cur_fsm_meta.get("verify")
            )
            self._state_machines.append(
                SpecStateMachine(
                    mermaid=content,
                    target_method=target,
                    terminal_check=self._cur_fsm_meta.get("terminal_check"),
                    accepted_variant=self._cur_fsm_meta.get("accepted"),
                    rejected_variant=self._cur_fsm_meta.get("rejected"),
                )
            )
            self._cur_fsm_meta = {}
            if self._cur_sub == "fsm":
                self._cur_sub = ""
        elif self._section == "sequence" or self._section.startswith("sequence:"):
            participants, perrs = parse_sequence_participants(content)
            for msg in perrs:
                self._err(msg)
            self._sequences.append(
                SpecSequence(
                    label=self._cur_seq_label,
                    mermaid=content,
                    seed=self._cur_seq_seed,
                    participants=participants,
                )
            )
        elif self._section == "topology":
            self._topology = content

    def _process_line(self, stripped: str, idx: int) -> None:
        if stripped.startswith("# "):
            self._h1_count += 1
            if self._h1_count > 1:
                self._err("duplicate top-level '# <name>' heading", line=idx)
            else:
                self._name = stripped[2:].strip()
            self._section = "header"
            self._reset_sub_context()
            return
        if stripped.startswith("## "):
            self._handle_h2(stripped[3:].strip(), idx)
            return
        if stripped.startswith("### ") and self._section in ("behavior", "interface", "tests"):
            self._handle_h3(stripped[4:].strip(), idx)
            return
        if stripped.startswith("#### ") and self._cur_fn is not None:
            self._handle_h4(stripped[5:].strip(), idx)
            return
        if not stripped:
            self._cur_table = None
            self._expecting_table_sep = False
            return
        self._dispatch_section_line(stripped, idx)

    def _dispatch_section_line(self, stripped: str, idx: int) -> None:
        if self._section == "header":
            self._description_lines.append(stripped)
        elif self._section == "permissions":
            self._parse_permissions_line(stripped, idx)
        elif self._section == "constants" and stripped.startswith("- "):
            const, err = parse_constant_bullet(stripped, idx)
            if err:
                self._err(err, line=idx)
            elif const is not None:
                if const.name in self._seen_constants:
                    self._err(f"duplicate constant '{const.name}'", line=idx)
                else:
                    self._seen_constants.add(const.name)
                    self._constants.append(const)
        elif self._section == "invariants" and stripped.startswith("- "):
            inv, err = parse_invariant_bullet(stripped, idx)
            if err:
                self._err(err, line=idx)
            elif inv is not None:
                self._invariants.append(inv)
        elif self._section == "limits":
            self._parse_limits_line(stripped, idx)
        elif self._section == "implements" and stripped.startswith("- "):
            imp, err = parse_implements_bullet(stripped, idx)
            if err:
                self._err(err, line=idx)
            elif imp is not None:
                self._implements.append(imp)
        elif self._section == "imports" and stripped.startswith("- "):
            spec_imp, err = parse_import_bullet(stripped, idx)
            if err:
                self._err(err, line=idx)
            elif spec_imp is not None:
                self._imports.append(spec_imp)
        elif self._section == "bindings":
            binding = parse_binding_bullet(stripped, idx)
            if binding is not None:
                if binding.interface in self._seen_binding_interfaces:
                    self._err(f"duplicate binding for interface '{binding.interface}'", line=idx)
                else:
                    self._seen_binding_interfaces.add(binding.interface)
                    self._bindings.append(binding)
        elif self._section == "expect failure":
            self._parse_expect_failure_line(stripped)
        elif self._section == "state machine":
            self._parse_fsm_directive(stripped)
        elif self._section == "sequence" or self._section.startswith("sequence:"):
            if stripped.startswith("- Seed:") and stripped[len("- Seed:") :].strip().isdigit():
                self._cur_seq_seed = int(stripped[len("- Seed:") :].strip())
        elif self._section in ("behavior", "interface", "tests") and self._cur_fn is not None:
            self._parse_function_body_line(stripped, idx)
        elif self._section and self._section not in CORE_H2 and not self._section.startswith("sequence:"):
            self._profile_sections.setdefault(self._section_raw, []).append(stripped)

    def _reset_sub_context(self) -> None:
        self._cur_fn = None
        self._cur_sub = ""
        self._cur_case = None
        self._pending_case_key = None
        self._cur_scenario = None
        self._cur_fuzz = None
        self._cur_sim = None
        self._cur_sim_bindings = set()
        self._cur_fsm_meta = {}
        self._cur_table = None
        self._expecting_table_sep = False

    def _handle_h2(self, heading: str, idx: int) -> None:
        self._reset_sub_context()
        low = heading.lower()
        is_multi = low == "sequence" or low.startswith("sequence:") or low == "state machine"
        if not is_multi:
            if low not in self._allowed_h2:
                self._err(f"unknown H2 section '{heading}'", line=idx)
            elif low in self._seen_h2:
                self._err(f"duplicate H2 section '{heading}'", line=idx)
            self._seen_h2.add(low)

        if low == "behavior":
            self._has_behavior = True
        elif low == "interface":
            self._has_interface = True
        elif low == "tests":
            self._has_tests = True
        elif low == "expect failure":
            self._has_expect_section = True
        elif low == "implements":
            self._implements_line = idx
        elif low == "sequence" or low.startswith("sequence:"):
            self._cur_seq_label = heading[len("sequence:") :].strip() if low.startswith("sequence:") else ""
            self._cur_seq_seed = None

        self._section = low
        self._section_raw = heading

    def _handle_h3(self, sig: str, idx: int) -> None:
        self._reset_sub_context()
        parse_signature = parse_python_signature if self._profile == "python" else parse_function_signature
        parsed = parse_signature(sig)
        if parsed is None:
            self._err(f"malformed function signature {sig!r}", line=idx)
            return
        fn_name, params, ret_type, errs = parsed
        for msg in errs:
            self._err(msg, line=idx, target=fn_name)
        self._cur_fn = SpecFunction(name=fn_name, parameters=params, return_type=ret_type, line=idx)
        self._functions.append(self._cur_fn)

    def _handle_h4(self, heading: str, idx: int) -> None:
        assert self._cur_fn is not None
        self._cur_table = None
        self._expecting_table_sep = False
        self._cur_case = None
        self._pending_case_key = None
        self._cur_scenario = None
        self._cur_fuzz = None
        self._cur_sim = None
        self._cur_sim_bindings = set()
        self._cur_fsm_meta = {}

        if heading == "State Machine":
            self._cur_sub = "fsm"
        elif heading.startswith("Case:"):
            self._cur_sub = "case"
            self._cur_case = SpecCase(label=heading[len("Case:") :].strip())
            self._cur_fn.cases.append(self._cur_case)
        elif heading.startswith("Scenario:"):
            self._cur_sub = "scenario"
            self._cur_scenario = SpecScenario(label=heading[len("Scenario:") :].strip())
            self._cur_fn.scenarios.append(self._cur_scenario)
        elif heading == "Fuzz" or heading.startswith("Fuzz ") or heading.startswith("Fuzz("):
            self._cur_sub = "fuzz"
            fuzz, err = parse_fuzz_heading(heading)
            if err:
                self._err(err, line=idx, target=self._cur_fn.name)
            elif fuzz is not None:
                self._cur_fuzz = fuzz
                self._cur_fn.fuzz.append(fuzz)
                if self._profile in CORE_03_PROFILES and fuzz.runs == 1:
                    self._single_run_fuzz.append((fuzz, idx, self._cur_fn.name))
        elif heading == "Simulate" or heading.startswith("Simulate ") or heading.startswith("Simulate("):
            self._cur_sub = "simulate"
            self._cur_sim_bindings = set()
            sim, err = parse_simulate_heading(heading)
            if err:
                self._err(err, line=idx, target=self._cur_fn.name)
            elif sim is not None:
                self._cur_sim = sim
                self._cur_fn.simulate.append(sim)
        else:
            self._cur_sub = ""

    def _parse_permissions_line(self, stripped: str, idx: int) -> None:
        if not stripped.startswith("- "):
            return
        body = stripped[2:].strip()
        if ":" not in body:
            return
        key, raw_val = (p.strip() for p in body.split(":", 1))
        key_low = key.lower()
        if key_low in ("only", "allow", "deny"):
            caps = [
                cleaned
                for part in raw_val.split(",")
                if (cleaned := part.strip().strip("`").strip())
            ]
            if not caps:
                self._err("permission directive must declare at least one capability", line=idx)
                return
            for cap in caps:
                cap_low = cap.lower()
                if cap_low in REMOVED_CAPABILITY_ALIASES:
                    self._err(
                        f"removed v0.1 capability alias '{cap}'; use canonical Core capabilities (SPEC.md §4.2)",
                        line=idx,
                    )
                    return
                if self._profile == "core" and cap_low not in CORE_CAPABILITIES:
                    self._err(
                        f"unrecognized Core capability '{cap}'; expected one of: {', '.join(sorted(CORE_CAPABILITIES))}",
                        line=idx,
                    )
                    return
            if key_low == "only":
                if self._perm_mode == "only":
                    self._err("duplicate '- Only:' permission directive", line=idx)
                    return
                if self._perm_mode == "allow":
                    self._err("cannot mix '- Only:' and '- Allow:' permission directives", line=idx)
                    return
                self._perm_mode = "only"
                self._perm_caps.extend(caps)
            elif key_low == "allow":
                if self._perm_mode == "only":
                    self._err("cannot mix '- Only:' and '- Allow:' permission directives", line=idx)
                    return
                self._perm_mode = "allow"
                self._perm_caps.extend(caps)
            else:
                self._perm_denied.extend(caps)
                if self._perm_mode == "unspecified":
                    self._perm_mode = "deny"
            return
        if key_low not in PROFILE_EXTRA_PERM_DIRECTIVES.get(self._profile, frozenset()):
            self._err(
                f"unrecognized permission directive '- {key}:'; use 'Only:', 'Allow:', or 'Deny:'",
                line=idx,
            )

    def _parse_limits_line(self, stripped: str, idx: int) -> None:
        if not stripped.startswith("- ") or ":" not in stripped:
            return
        key, val = (p.strip() for p in stripped[2:].split(":", 1))
        clean_val = val.strip().strip("`").strip()
        key_low = key.lower()
        if key_low in ("smt mode", "arithmetic"):
            self._err(
                f"removed limit directive alias '- {key}:'; use '- Overflow:'",
                line=idx,
            )
            return
        if key_low == "overflow":
            if self._has_explicit_overflow:
                self._err("duplicate '- Overflow:' directive in '## Limits'", line=idx)
                return
            low = clean_val.lower()
            if low not in ("checked", "unbounded", "bv"):
                self._err(
                    f"invalid overflow mode '{clean_val}'; expected one of: checked, unbounded, bv",
                    line=idx,
                )
                return
            self._overflow = low
            self._has_explicit_overflow = True
        else:
            self._limit_directives[key] = clean_val

    def _parse_expect_failure_line(self, stripped: str) -> None:
        if not stripped.startswith("- ") or ":" not in stripped:
            return
        key, val = (p.strip() for p in stripped[2:].split(":", 1))
        clean = unwrap_backticks(val) or val
        if key.lower() == "stage":
            self._expect_stage = clean
        elif key.lower() == "contains":
            self._expect_contains = clean

    def _parse_fsm_directive(self, stripped: str) -> None:
        if not stripped.startswith("- ") or ":" not in stripped:
            return
        key, val = (p.strip() for p in stripped[2:].split(":", 1))
        clean = unwrap_backticks(val) or val
        mapping = {"verify": "verify", "terminal check": "terminal_check", "accepted": "accepted", "rejected": "rejected"}
        if key.lower() in mapping:
            self._cur_fsm_meta[mapping[key.lower()]] = clean

    def _parse_function_body_line(self, stripped: str, idx: int) -> None:
        assert self._cur_fn is not None
        if self._cur_sub == "fsm":
            self._parse_fsm_directive(stripped)
            return
        if self._cur_sub == "case" and self._cur_case is not None:
            if stripped.startswith("- ") and ":" in stripped:
                raw_k, raw_v = stripped[2:].split(":", 1)
                key = unwrap_backticks(raw_k) or raw_k.strip()
                param_names = {p.name for p in self._cur_fn.parameters}
                case_err = validate_case_binding(key, param_names, set(self._cur_case.bindings.keys()))
                if case_err:
                    self._err(case_err, line=idx, target=self._cur_fn.name)
                    return
                val = raw_v.strip()
                if val:
                    self._cur_case.bindings[key] = unwrap_backticks(val) or val
                    self._pending_case_key = None
                else:
                    self._pending_case_key = key
            return
        if self._cur_sub == "scenario" and self._cur_scenario is not None:
            if stripped.startswith("- "):
                body = stripped[2:].strip()
                if body.startswith("Fault "):
                    if self._profile == "core":
                        self._err(
                            "'- Fault' directive is a profile extension and is not allowed in Core",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    expr = unwrap_backticks(body[len("Fault ") :])
                    if expr is None:
                        self._err(
                            "Scenario '- Fault' directive must be backtick-delimited",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    self._cur_scenario.steps.append(SpecScenarioStep(kind="fault", expression=expr))
                    return
                for prefix, kind in (("Given ", "given"), ("When ", "when"), ("Then ", "then")):
                    if body.startswith(prefix):
                        expr = unwrap_backticks(body[len(prefix) :]) or body[len(prefix) :].strip()
                        if kind == "given":
                            given_err = validate_scenario_given_clause(expr)
                            if given_err:
                                self._err(given_err, line=idx, target=self._cur_fn.name)
                                return
                        elif kind == "then":
                            then_err = validate_scenario_then_clause(expr)
                            if then_err:
                                self._err(then_err, line=idx, target=self._cur_fn.name)
                                return
                        self._cur_scenario.steps.append(SpecScenarioStep(kind=kind, expression=expr))
                        return
            return
        if self._cur_sub == "fuzz" and self._cur_fuzz is not None:
            if stripped.startswith("- "):
                prop = unwrap_backticks(stripped[2:])
                if prop is not None:
                    self._cur_fuzz.properties.append(prop)
            return
        if self._cur_sub == "simulate" and self._cur_sim is not None:
            if stripped.startswith("- "):
                body = stripped[2:].strip()
                if body.startswith("Given "):
                    if self._cur_sim.properties or self._cur_sim.bindings:
                        self._err(
                            "Simulate '- Given' directives must appear before bindings and property bullets",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    expr = unwrap_backticks(body[len("Given ") :])
                    if expr is None:
                        self._err(
                            "Simulate '- Given' directive must be backtick-delimited",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    if SIM_SEED_CLAUSE_RE.match(expr.strip()):
                        self._err(
                            "Simulate '- Given' must not declare 'seed = ...'; seed range is controlled by the Simulate header",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    self._cur_sim.given.append(expr)
                    return
                if body.startswith("Fault "):
                    if self._profile == "core":
                        self._err(
                            "'- Fault' directive is a profile extension and is not allowed in Core",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    if self._cur_sim.properties:
                        self._err(
                            "Simulate '- Fault' directives must appear before property bullets",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    expr = unwrap_backticks(body[len("Fault ") :])
                    if expr is None:
                        self._err(
                            "Simulate '- Fault' directive must be backtick-delimited",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    self._cur_sim.faults.append(expr)
                    return
                prop = unwrap_backticks(body)
                if prop is None:
                    self._err(
                        "Simulate property bullet must be backtick-delimited",
                        line=idx,
                        target=self._cur_fn.name,
                    )
                    return
                sim_let, let_err = parse_simulate_let(prop, idx)
                if let_err:
                    self._err(let_err, line=idx, target=self._cur_fn.name)
                    return
                if sim_let is not None:
                    if self._cur_sim.properties:
                        self._err(
                            "Simulate 'let' bindings must appear before property bullets",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    if sim_let.name in self._cur_sim_bindings:
                        self._err(
                            f"duplicate Simulate 'let' binding '{sim_let.name}'",
                            line=idx,
                            target=self._cur_fn.name,
                        )
                        return
                    self._cur_sim_bindings.add(sim_let.name)
                    self._cur_sim.bindings.append(sim_let)
                    return
                self._cur_sim.properties.append(prop)
            return
        if stripped.startswith("|"):
            self._parse_table_line(stripped, idx)
        elif stripped.startswith("- "):
            body = stripped[2:].strip()
            if body.startswith("Then "):
                self._err(
                    "'- Then' shorthand is not valid in contract clauses; use '- Returns `result ...`'",
                    line=idx,
                    target=self._cur_fn.name,
                )
                return
            unchecked_reason, unchecked_err = parse_unchecked_bullet(body)
            if unchecked_err is not None:
                self._err(unchecked_err, line=idx, target=self._cur_fn.name)
                return
            if unchecked_reason is not None:
                if self._section != "behavior":
                    self._err(
                        "'- Unchecked:' is only valid on '## Behavior' exports",
                        line=idx,
                        target=self._cur_fn.name,
                    )
                elif self._cur_fn.unchecked_reason is not None:
                    self._err(
                        f"duplicate '- Unchecked:' directive on '{self._cur_fn.name}'",
                        line=idx,
                        target=self._cur_fn.name,
                    )
                else:
                    self._cur_fn.unchecked_reason = unchecked_reason
                return
            contract = parse_contract_bullet(body, idx)
            if contract is None and body.startswith("When "):
                self._err(
                    "malformed '- When' clause; expected '- When `<cond>`, returns `<post>`'",
                    line=idx,
                    target=self._cur_fn.name,
                )
                return
            if contract is not None:
                prim_err = validate_contract_primitives(contract.expression)
                if prim_err is None and contract.condition:
                    prim_err = validate_contract_primitives(contract.condition)
                if prim_err is not None:
                    self._err(prim_err, line=idx, target=self._cur_fn.name)
                elif contract.kind == "given" and contains_result_ident(contract.expression):
                    self._err(
                        "'result' is out of scope in '- Given' precondition",
                        line=idx,
                        target=self._cur_fn.name,
                    )
                elif contract.kind == "when_returns" and contract.condition and contains_result_ident(contract.condition):
                    self._err(
                        "'result' is out of scope in '- When' condition",
                        line=idx,
                        target=self._cur_fn.name,
                    )
                else:
                    self._cur_fn.contracts.append(contract)

    def _parse_table_line(self, stripped: str, idx: int) -> None:
        assert self._cur_fn is not None
        if self._cur_table is None:
            self._cur_table = SpecExampleTable(headers=split_table_row(stripped))
            self._cur_fn.examples = self._cur_table
            self._expecting_table_sep = True
            return
        if self._expecting_table_sep:
            if not TABLE_SEP_RE.match(stripped):
                self._err("expected Markdown table separator row", line=idx, target=self._cur_fn.name)
            self._expecting_table_sep = False
            return
        cells = split_table_row(stripped)
        if len(cells) != len(self._cur_table.headers):
            self._err(
                f"example table row has {len(cells)} cell(s), expected {len(self._cur_table.headers)}",
                line=idx,
                target=self._cur_fn.name,
            )
            return
        self._cur_table.rows.append(cells)

    def _finalize_document(self) -> None:
        if self._h1_count == 0:
            self._err("missing top-level '# <name>' heading", line=1)
        if sum((self._has_behavior, self._has_interface, self._has_tests)) > 1:
            self._err("document may declare at most one of '## Behavior', '## Interface', or '## Tests'")
        if self._implements_line is not None and (self._has_interface or self._has_tests):
            self._err("'## Implements' is not allowed on '## Interface' or '## Tests' documents", line=self._implements_line)
        if self._has_expect_section and self._expect_stage is None:
            self._err("'## Expect Failure' requires a '- Stage: `<stage>`' directive")
        elif self._expect_stage is not None and self._expect_stage not in VALID_STAGES:
            self._err(
                f"invalid '## Expect Failure' stage '{self._expect_stage}'; "
                f"expected one of: {', '.join(sorted(VALID_STAGES))}"
            )
        for fuzz, line, target in self._single_run_fuzz:
            if fuzz_has_distinct_endpoints(fuzz, self._constants):
                self._err("a varying Fuzz range requires at least two runs", line=line, target=target)
        for fn in self._functions:
            for fuzz in fn.fuzz:
                if not fuzz.properties:
                    self._err("Fuzz block must declare at least one property bullet", target=fn.name)
            for sim in fn.simulate:
                if not sim.properties:
                    self._err("Simulate block must declare at least one property bullet", target=fn.name)
            if self._has_behavior:
                has_post = any(c.kind in ("returns", "when_returns") for c in fn.contracts)
                has_table = fn.examples is not None and len(fn.examples.rows) > 0
                has_concrete = has_table or bool(fn.cases or fn.scenarios or fn.fuzz or fn.simulate)
                has_diagram = bool(self._state_machines or self._sequences)
                if fn.unchecked_reason is None and not (has_post or has_concrete or has_diagram):
                    self._err(
                        f"Behavior export '{fn.name}' has no contract, executable check, or '- Unchecked: `<reason>`' justification",
                        line=fn.line,
                        target=fn.name,
                    )
                ret_low = fn.return_type.strip().lower()
                if (
                    fn.unchecked_reason is None
                    and ret_low in ("bool", "boolean")
                    and not has_post
                    and not fn.scenarios
                    and not fn.fuzz
                    and not fn.simulate
                    and not has_diagram
                    and (has_table or bool(fn.cases))
                ):
                    outcomes: set[str] = set()
                    if has_table and fn.examples is not None:
                        ret_col = -1
                        for ci, hdr in enumerate(fn.examples.headers):
                            if hdr.strip().strip("`").lower() == "returns":
                                ret_col = ci
                                break
                        if ret_col >= 0:
                            for row in fn.examples.rows:
                                if ret_col < len(row):
                                    val = row[ret_col].strip().strip("`").lower()
                                    if val in ("true", "false"):
                                        outcomes.add(val)
                    for case in fn.cases:
                        if "returns" in case.bindings:
                            val = case.bindings["returns"].strip().strip("`").lower()
                            if val in ("true", "false"):
                                outcomes.add(val)
                    if outcomes and not ({"true", "false"} <= outcomes):
                        missing = "false" if "true" in outcomes else "true"
                        self._err(
                            f"bool export '{fn.name}' verified by concrete examples only must cover both 'true' and 'false' outcomes (missing '{missing}')",
                            line=fn.line,
                            target=fn.name,
                        )
