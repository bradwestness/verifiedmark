"""Pure lexical and single-line directive helpers for VerifiedMark Core v0.5."""

from __future__ import annotations

from collections.abc import Iterable
import pathlib
import re

from verifiedmark.model import (
    SpecBinding,
    SpecConstant,
    SpecContract,
    SpecFuzz,
    SpecImplements,
    SpecImport,
    SpecInvariant,
    SpecParameter,
    SpecSequenceParticipant,
    SpecSimulate,
    SpecSimulateBinding,
)

IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
SIG_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)*$")
FILE_REF_RE = re.compile(r'@file\("([^"]*)"\)')
FUZZ_HEAD_RE = re.compile(r"^Fuzz\s*\(\s*(\d+)\s+runs\s*(?:,(.*))?\)$")
SIM_HEAD_RE = re.compile(r"^Simulate\s*\(\s*(\d+)\s+seeds?(?:\s*,\s*seed_start\s*:\s*(\d+))?\s*\)$")
SIM_SEED_CLAUSE_RE = re.compile(r"^seed\s*=")
INT64_MAX = (1 << 63) - 1
TABLE_SEP_RE = re.compile(r"^\|(?:\s*:?-{3,}:?\s*\|)+$")
WHEN_RE = re.compile(r"^When\s+`([^`]+)`\s*,\s*returns\s+`([^`]+)`$")
IMPORT_ALLOW_RE = re.compile(r"\s*\(\s*allow\s*:\s*([^)]*)\)\s*$")
IMPORT_FROM_RE = re.compile(r"^`([^`]+)`\s+from\s+`([^`]+)`$")
SIM_LET_RE = re.compile(r"^let\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$")
HTTP_CALLED_COUNT_RE = re.compile(
    r'^http\s+(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+(?:"[^"]+"|\'[^\']+\')\s+was\s+called\s+(\S+)\s+times(?:\s+in\s+last\s+call)?$'
)
PROC_CALLED_COUNT_RE = re.compile(
    r'^proc\s+(?:"[^"]+"|\'[^\']+\')\s+was\s+called\s+(\S+)\s+times(?:\s+in\s+last\s+call)?$'
)
PROC_GIVEN_EXIT_RE = re.compile(
    r'^proc\s+(?:"[^"]+"|\'[^\']+\')(?:\s+\[[^\]]*\])?\s*->\s*(?:(not_found|timeout)|exit\s+(\S+)(?:\s+.*)?)$'
)
HTTP_RESP_STATUS_RE = re.compile(r"^http\s+response\s+status\s*==\s*(\S+)$")
HTTP_RESP_HEADER_RE = re.compile(r'^http\s+response\s+header\s+(?:"([^"]*)"|\'([^\']*)\')\s+(?:==|contains)\s+.+$')
FS_DIR_RE = re.compile(r'^fs\s+dir\s+(?:"([^"]*)"|\'([^\']*)\')\s+(?:exists|is\s+absent|contains\s+.+)$')
DOTTED_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*$")
FAILS_WITH_RE = re.compile(r'^fails\s+with\s+(?:"([^"]+)"|\'([^\']+)\')$')
SEQ_PARTICIPANT_RE = re.compile(r"^(?:participant|actor)\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s+as\s+(.+))?$")


def unwrap_backticks(value: str) -> str | None:
    s = value.strip()
    if len(s) >= 3 and s[0] == "`" and s[-1] == "`" and "`" not in s[1:-1]:
        return s[1:-1]
    return None


def detect_fence_open(stripped: str) -> tuple[str, int, str] | None:
    if stripped.startswith("```"):
        n = len(stripped) - len(stripped.lstrip("`"))
        info = stripped[n:].strip()
        if "`" not in info:
            return ("`", n, info)
    if stripped.startswith("~~~"):
        n = len(stripped) - len(stripped.lstrip("~"))
        info = stripped[n:].strip()
        if "~" not in info:
            return ("~", n, info)
    return None


def is_safe_relative_path(ref: str, *, allow_parent: bool = False) -> bool:
    """Validate a Safe Relative Path (SPEC.md §2): spec-local by default, workspace-confined when allow_parent=True."""
    if not ref or ref != ref.strip():
        return False
    if ref.startswith("/") or ref.startswith("\\") or ":" in ref:
        return False
    if not allow_parent and (".." in ref or ".." in pathlib.PurePosixPath(ref).parts):
        return False
    return not any(ord(ch) < 32 for ch in ref)


def find_unsafe_at_file_refs(stripped: str) -> list[str]:
    return [ref for ref in FILE_REF_RE.findall(stripped) if not is_safe_relative_path(ref)]


def split_table_row(line: str) -> list[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    cells: list[str] = []
    cur: list[str] = []
    in_ticks = False
    in_quotes = False
    escaped = False
    for ch in inner:
        if escaped:
            cur.append(ch)
            escaped = False
            continue
        if ch == "\\" and (in_quotes or not in_ticks):
            cur.append(ch)
            escaped = True
            continue
        if ch == "`" and not in_quotes:
            in_ticks = not in_ticks
            cur.append(ch)
        elif ch == '"' and not in_ticks:
            in_quotes = not in_quotes
            cur.append(ch)
        elif ch == "|" and not in_ticks and not in_quotes:
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    cells.append("".join(cur).strip())
    return cells


def _split_top_level_commas(text: str) -> list[str]:
    parts: list[str] = []
    cur: list[str] = []
    depth_paren = 0
    depth_angle = 0
    depth_bracket = 0
    for ch in text:
        if ch == "(":
            depth_paren += 1
        elif ch == ")":
            depth_paren = max(0, depth_paren - 1)
        elif ch == "<":
            depth_angle += 1
        elif ch == ">":
            depth_angle = max(0, depth_angle - 1)
        elif ch == "[":
            depth_bracket += 1
        elif ch == "]":
            depth_bracket = max(0, depth_bracket - 1)
        elif ch == "," and depth_paren == 0 and depth_angle == 0 and depth_bracket == 0:
            parts.append("".join(cur))
            cur = []
            continue
        cur.append(ch)
    parts.append("".join(cur))
    return parts


def parse_function_signature(sig: str) -> tuple[str, list[SpecParameter], str, list[str]] | None:
    inner = unwrap_backticks(sig)
    if inner is None:
        return None
    open_idx = inner.find("(")
    if open_idx <= 0:
        return None
    fn_name = inner[:open_idx].strip()
    if not SIG_NAME_RE.match(fn_name):
        return None
    depth = 0
    close_idx = -1
    for idx in range(open_idx, len(inner)):
        if inner[idx] == "(":
            depth += 1
        elif inner[idx] == ")":
            depth -= 1
            if depth == 0:
                close_idx = idx
                break
    if close_idx < 0:
        return None
    params_raw = inner[open_idx + 1 : close_idx].strip()
    tail = inner[close_idx + 1 :].strip()
    if not tail.startswith("->"):
        return None
    ret_type = tail[2:].strip()
    if not ret_type:
        return None
    params: list[SpecParameter] = []
    errors: list[str] = []
    if params_raw:
        for raw_param in _split_top_level_commas(params_raw):
            part = raw_param.strip()
            if part in ("self", "&self", "&mut self"):
                params.append(SpecParameter(name="self", type=part))
                continue
            if ":" not in part:
                errors.append(f"malformed parameter '{part}' in '{fn_name}'")
                continue
            pname, ptype = (p.strip() for p in part.split(":", 1))
            if not pname or not ptype:
                errors.append(f"malformed parameter '{part}' in '{fn_name}'")
                continue
            if pname.lower() == "result":
                errors.append("forbidden reserved parameter name 'result'")
            params.append(SpecParameter(name=pname, type=ptype))
    return fn_name, params, ret_type, errors


def parse_constant_bullet(stripped: str, line: int) -> tuple[SpecConstant | None, str | None]:
    inner = unwrap_backticks(stripped[2:].strip())
    if inner is None or "=" not in inner:
        return None, f"malformed constant declaration '{stripped}'"
    name, val = (p.strip() for p in inner.split("=", 1))
    if not IDENT_RE.match(name) or not val:
        return None, f"invalid constant identifier or value in '{inner}'"
    if name.lower() == "result":
        return None, "forbidden reserved constant name 'result'"
    return SpecConstant(name=name, raw_value=val, line=line), None


def parse_invariant_bullet(stripped: str, line: int) -> tuple[SpecInvariant | None, str | None]:
    body = stripped[2:].strip()
    if not body.startswith("`"):
        return None, f"malformed invariant declaration '{stripped}'"
    close = body.find("`", 1)
    if close < 2:
        return None, f"malformed invariant declaration '{stripped}'"
    type_name = body[1:close].strip()
    rest = body[close + 1 :].strip()
    expr = unwrap_backticks(rest[1:].strip()) if rest.startswith(":") else None
    if not IDENT_RE.match(type_name) or expr is None:
        return None, f"malformed invariant declaration '{stripped}'"
    return SpecInvariant(type_name=type_name, expression=expr, line=line), None


def parse_binding_bullet(stripped: str, line: int) -> SpecBinding | None:
    if not stripped.startswith("- ") or "=" not in stripped:
        return None
    left, right = (p.strip() for p in stripped[2:].split("=", 1))
    iface = unwrap_backticks(left) or left
    impl = unwrap_backticks(right) or right
    if iface and impl:
        return SpecBinding(interface=iface, implementation=impl, line=line)
    return None


def parse_implements_bullet(stripped: str, line: int) -> tuple[SpecImplements | None, str | None]:
    if not stripped.startswith("- "):
        return None, None
    body = stripped[2:].strip()
    if ":" in body:
        # Split on ':' outside backticks so `Type` : `iface` or `Type` : `a/b` works cleanly.
        in_ticks = False
        colon_idx = -1
        for i, ch in enumerate(body):
            if ch == "`":
                in_ticks = not in_ticks
            elif ch == ":" and not in_ticks:
                colon_idx = i
                break
        if colon_idx >= 0:
            left = unwrap_backticks(body[:colon_idx].strip())
            right = unwrap_backticks(body[colon_idx + 1 :].strip())
            if not left or not right:
                return None, f"malformed implements declaration '{stripped}'"
            return SpecImplements(target=left.strip(), interface=right.strip(), line=line), None
    iface = unwrap_backticks(body)
    if not iface:
        return None, f"malformed implements declaration '{stripped}'"
    return SpecImplements(interface=iface.strip(), line=line), None


def parse_import_bullet(stripped: str, line: int) -> tuple[SpecImport | None, str | None]:
    if not stripped.startswith("- "):
        return None, None
    body = stripped[2:].strip()
    allow: list[str] = []
    m_allow = IMPORT_ALLOW_RE.search(body)
    if m_allow:
        raw_caps = m_allow.group(1)
        allow = [cleaned for part in raw_caps.split(",") if (cleaned := part.strip().strip("`").strip())]
        if not allow:
            return None, f"import '(allow: ...)' must declare at least one capability in '{stripped}'"
        body = body[: m_allow.start()].strip()

    alias: str | None = None
    path: str | None = None
    m_from = IMPORT_FROM_RE.match(body)
    if m_from:
        alias = m_from.group(1).strip()
        path = m_from.group(2).strip()
        if not IDENT_RE.match(alias):
            return None, f"invalid import alias '{alias}' in '{stripped}'"
    else:
        path = unwrap_backticks(body)

    if path is None or not is_safe_relative_path(path, allow_parent=True):
        return None, f"malformed or unsafe import path in '{stripped}'"
    return SpecImport(path=path, line=line, alias=alias, allow=allow), None


def contains_result_ident(expr: str) -> bool:
    """Return True if bare identifier `result` appears outside string literals and not after '.'."""
    in_quote: str | None = None
    escaped = False
    n = len(expr)
    i = 0
    while i < n:
        ch = expr[i]
        if escaped:
            escaped = False
            i += 1
            continue
        if in_quote is not None:
            if ch == "\\":
                escaped = True
            elif ch == in_quote:
                in_quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            in_quote = ch
            i += 1
            continue
        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            if expr[start:i] == "result":
                prev = start - 1
                while prev >= 0 and expr[prev].isspace():
                    prev -= 1
                if prev < 0 or expr[prev] != ".":
                    return True
            continue
        i += 1
    return False


def parse_fuzz_heading(heading: str) -> tuple[SpecFuzz | None, str | None]:
    m = FUZZ_HEAD_RE.match(heading)
    if not m:
        return None, f"malformed Fuzz heading '{heading}'"
    runs = int(m.group(1))
    if runs < 1 or runs > 10_000:
        return None, f"Fuzz runs '{runs}' must be in 1..10000"
    gens: dict[str, str] = {}
    rest = (m.group(2) or "").strip()
    if rest:
        for entry in _split_top_level_commas(rest):
            if ":" in entry:
                gname, gspec = entry.split(":", 1)
                key = unwrap_backticks(gname) or gname.strip()
                gens[key] = gspec.strip()
    return SpecFuzz(runs=runs, generators=gens), None


def fuzz_has_distinct_endpoints(fuzz: SpecFuzz, constants: Iterable[SpecConstant]) -> bool:
    """Return True if any standard generator in a Fuzz block has distinct lower and upper bounds."""
    values = {constant.name: constant.raw_value for constant in constants}

    def integer(raw: str) -> int | None:
        token = raw.strip()
        token = values.get(token, token).replace("_", "").replace(",", "")
        base = 16 if token.lstrip("+-").lower().startswith("0x") else 10
        try:
            return int(token, base)
        except ValueError:
            return None

    for generator in fuzz.generators.values():
        match = re.fullmatch(r"(?:int|bytes|ascii|buf)\((.*)\)", generator)
        if match is None:
            continue
        for bounds in _split_top_level_commas(match[1]):
            first, split, last = bounds.partition("..=")
            if not split:
                continue
            lower, upper = integer(first), integer(last)
            if lower is not None and upper is not None and lower != upper:
                return True
    return False


def parse_simulate_let(expr: str, line: int) -> tuple[SpecSimulateBinding | None, str | None]:
    """Parse an immutable `let <ident> = <expr>` binding inside #### Simulate (Core §8.5)."""
    stripped = expr.strip()
    if not stripped.startswith("let ") and stripped != "let":
        return None, None
    m = SIM_LET_RE.match(stripped)
    if not m:
        return None, f"malformed Simulate 'let' binding '{stripped}'"
    name, rhs = m.group(1), m.group(2).strip()
    if name.lower() == "result":
        return None, "Simulate 'let' binding must not use reserved name 'result'"
    if not rhs:
        return None, f"Simulate 'let' binding '{name}' requires an initializer expression"
    return SpecSimulateBinding(name=name, expression=rhs, line=line), None


def validate_case_binding(key: str, param_names: set[str], existing_keys: set[str]) -> str | None:
    """Validate Core 0.4 #### Case binding keys (`returns.<field>`, `after <param>[.<field>]`)."""
    if key == "returns":
        if any(k.startswith("returns.") for k in existing_keys):
            return "cannot mix bare 'returns' with field-level 'returns.<field>' assertions in the same #### Case"
        return None
    if key.startswith("returns."):
        if "returns" in existing_keys:
            return "cannot mix bare 'returns' with field-level 'returns.<field>' assertions in the same #### Case"
        field_path = key[len("returns.") :]
        if not DOTTED_IDENT_RE.match(field_path):
            return f"malformed return field assertion '{key}'; expected 'returns.<field>[.<subfield>]*'"
        return None
    if key.startswith("after ") or key == "after":
        target = key[len("after ") :].strip() if key.startswith("after ") else ""
        if not DOTTED_IDENT_RE.match(target):
            return f"malformed post-call assertion '{key}'; expected 'after <param>[.<field>]*'"
        root = target.split(".", 1)[0]
        if root not in param_names:
            return f"post-call assertion '{key}' references unknown parameter '{root}'"
        return None
    return None


def validate_scenario_given_clause(expr: str) -> str | None:
    """Validate Core 0.4 scenario `- Given` proc, fs dir, and http request setup clauses."""
    stripped = expr.strip()
    if stripped.startswith("proc "):
        m = PROC_GIVEN_EXIT_RE.match(stripped)
        if not m:
            return (
                f"malformed proc fixture '{stripped}'; "
                "expected 'proc \"<cmd>\" [<args>] -> exit <int> [stdout ...] [stderr ...]' or '-> not_found|timeout'"
            )
        exit_tok = m.group(2)
        if exit_tok is not None:
            try:
                int(exit_tok)
            except ValueError:
                return f"malformed proc exit code '{exit_tok}' in '{stripped}'; expected integer"
        return None
    if stripped.startswith("fs dir "):
        m = FS_DIR_RE.match(stripped)
        if not m:
            return f"malformed fs dir fixture '{stripped}'; expected 'fs dir \"<path>\" exists'"
        rel = m.group(1) if m.group(1) is not None else m.group(2)
        if not is_safe_relative_path(rel):
            return f"unsafe fs dir path '{rel}' in '{stripped}'"
        return None
    return None


def validate_scenario_then_clause(expr: str) -> str | None:
    """Validate Core 0.4 scenario `- Then` HTTP, proc, fs dir, and `fails with` assertions."""
    stripped = expr.strip()
    if stripped.startswith("fails with") or stripped == "fails":
        if not FAILS_WITH_RE.match(stripped):
            return f"malformed scenario failure assertion '{stripped}'; expected 'fails with \"<fault>\"'"
        return None
    if stripped.startswith("http ") and " times" in stripped:
        m = HTTP_CALLED_COUNT_RE.match(stripped)
        if not m or not m.group(2).isdigit():
            return (
                f"malformed HTTP request-count assertion '{stripped}'; "
                "expected 'http <METHOD> \"<url>\" was called <N> times [in last call]' with non-negative integer N"
            )
        return None
    if stripped.startswith("proc ") and " times" in stripped:
        m = PROC_CALLED_COUNT_RE.match(stripped)
        if not m or not m.group(1).isdigit():
            return (
                f"malformed proc call-count assertion '{stripped}'; "
                "expected 'proc \"<cmd>\" was called <N> times [in last call]' with non-negative integer N"
            )
        return None
    if stripped.startswith("http response status"):
        m = HTTP_RESP_STATUS_RE.match(stripped)
        if not m or not m.group(1).isdigit() or not (100 <= int(m.group(1)) <= 599):
            return (
                f"malformed HTTP response status assertion '{stripped}'; "
                "expected 'http response status == <status>' with integer 100..=599"
            )
        return None
    if stripped.startswith("http response header"):
        m = HTTP_RESP_HEADER_RE.match(stripped)
        if not m:
            return (
                f"malformed HTTP response header assertion '{stripped}'; "
                "expected 'http response header \"<name>\" ==|contains <bytes>'"
            )
        hname = m.group(1) if m.group(1) is not None else m.group(2)
        if not hname.strip():
            return f"HTTP response header name must be non-empty in '{stripped}'"
        return None
    if stripped.startswith("fs dir "):
        m = FS_DIR_RE.match(stripped)
        if not m:
            return (
                f"malformed fs dir assertion '{stripped}'; "
                "expected 'fs dir \"<path>\" exists | is absent | contains \"<name>\"'"
            )
        rel = m.group(1) if m.group(1) is not None else m.group(2)
        if not is_safe_relative_path(rel):
            return f"unsafe fs dir path '{rel}' in '{stripped}'"
        return None
    return None


def parse_sequence_participants(mermaid: str) -> tuple[list[SpecSequenceParticipant], list[str]]:
    """Parse `participant` / `actor` declarations in a Mermaid sequenceDiagram (Core §9.2)."""
    participants: list[SpecSequenceParticipant] = []
    errors: list[str] = []
    seen: set[str] = set()
    for raw_line in mermaid.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("%%"):
            continue
        if line.startswith("participant ") or line.startswith("actor "):
            m = SEQ_PARTICIPANT_RE.match(line)
            if not m:
                errors.append(f"malformed sequence participant declaration '{line}'")
                continue
            alias = m.group(1)
            target = m.group(2).strip() if m.group(2) is not None else None
            if alias in seen:
                errors.append(f"duplicate sequence participant alias '{alias}'")
                continue
            seen.add(alias)
            participants.append(SpecSequenceParticipant(alias=alias, target=target))
    return participants, errors


def parse_simulate_heading(heading: str) -> tuple[SpecSimulate | None, str | None]:
    m = SIM_HEAD_RE.match(heading)
    if not m:
        return None, f"malformed Simulate heading '{heading}'"
    seeds = int(m.group(1))
    if seeds < 1 or seeds > 10_000:
        return None, f"Simulate seeds '{seeds}' must be in 1..10000"
    seed_start = int(m.group(2)) if m.group(2) is not None else 1
    if seed_start < 0 or seed_start > INT64_MAX - (seeds - 1):
        return None, f"Simulate seed range [{seed_start}..{seed_start + seeds - 1}] exceeds signed 64-bit bounds"
    return SpecSimulate(seeds=seeds, seed_start=seed_start), None


def parse_contract_bullet(body: str, line: int) -> SpecContract | None:
    if body.startswith("Given "):
        expr = unwrap_backticks(body[len("Given ") :])
        return SpecContract(kind="given", expression=expr, line=line) if expr is not None else None
    if body.startswith("Returns "):
        expr = unwrap_backticks(body[len("Returns ") :])
        return SpecContract(kind="returns", expression=expr, line=line) if expr is not None else None
    m = WHEN_RE.match(body)
    if m:
        return SpecContract(kind="when_returns", condition=m.group(1), expression=m.group(2), line=line)
    return None


def parse_unchecked_bullet(body: str) -> tuple[str | None, str | None]:
    """Parse `- Unchecked: `<reason>`` directive (Core v0.5 §6.1)."""
    if not body.startswith("Unchecked"):
        return None, None
    rest = body[len("Unchecked") :]
    if rest and rest[0] not in (":", " ", "\t"):
        return None, None
    stripped_rest = rest.strip()
    if not stripped_rest.startswith(":"):
        return None, "malformed '- Unchecked' directive; expected '- Unchecked: `<reason>`'"
    val = stripped_rest[1:].strip()
    reason = unwrap_backticks(val)
    if reason is None or not reason.strip():
        return None, "'- Unchecked:' requires a non-empty backtick-delimited reason (e.g. '- Unchecked: `FFI wrapper`')"
    return reason.strip(), None


def validate_contract_primitives(expr: str) -> str | None:
    """Validate Core v0.5 built-in quantifier/collection primitive arity (`forall`, `exists`, `count`, `permutation`)."""
    in_quote: str | None = None
    escaped = False
    n = len(expr)
    i = 0
    while i < n:
        ch = expr[i]
        if escaped:
            escaped = False
            i += 1
            continue
        if in_quote is not None:
            if ch == "\\":
                escaped = True
            elif ch == in_quote:
                in_quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            in_quote = ch
            i += 1
            continue
        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            ident = expr[start:i]
            prev = start - 1
            while prev >= 0 and expr[prev].isspace():
                prev -= 1
            if (prev < 0 or expr[prev] != ".") and ident in ("forall", "exists", "count", "permutation"):
                j = i
                while j < n and expr[j].isspace():
                    j += 1
                if j < n and expr[j] == "(":
                    depth = 0
                    q: str | None = None
                    esc = False
                    close = -1
                    for k in range(j, n):
                        c = expr[k]
                        if esc:
                            esc = False
                            continue
                        if q is not None:
                            if c == "\\":
                                esc = True
                            elif c == q:
                                q = None
                            continue
                        if c in ('"', "'"):
                            q = c
                        elif c == "(":
                            depth += 1
                        elif c == ")":
                            depth -= 1
                            if depth == 0:
                                close = k
                                break
                    if close < 0:
                        return f"unclosed '{ident}(...)' expression"
                    inner = expr[j + 1 : close].strip()
                    args = [a.strip() for a in _split_top_level_commas(inner)] if inner else []
                    if ident == "permutation":
                        if len(args) != 2 or any(not a for a in args):
                            return f"'{ident}(a, b)' requires exactly 2 arguments, got {len(args)}"
                    else:
                        if len(args) != 4 or any(not a for a in args):
                            return f"'{ident}(i, lo, hi, body)' requires exactly 4 arguments, got {len(args)}"
                        if not IDENT_RE.match(args[0]) or args[0].lower() == "result":
                            return f"'{ident}' binder '{args[0]}' must be a valid non-reserved identifier"
            continue
        i += 1
    return None
