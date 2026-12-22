# VerifiedMark Machine Output & Agent Oracle Convention (`v0.5`)

**Status:** Working Draft `v0.5`  
**Core Reference:** [`SPEC.md`](./SPEC.md) (`verifiedmark-core/0.5`, Section 12)  
**Schemas:**
- Normative Report Schema: [`schemas/verify-report.v0.5.schema.json`](./schemas/verify-report.v0.5.schema.json) (`https://verifiedmark.westness.cc/schemas/verify-report.v0.5.schema.json`)
- Canonical AST Schema: [`schemas/ast.v0.5.schema.json`](./schemas/ast.v0.5.schema.json) (`https://verifiedmark.westness.cc/schemas/ast.v0.5.schema.json`)
- Optional MCP Oracle Schemas: [`schemas/oracle-mcp.v0.5.schema.json`](./schemas/oracle-mcp.v0.5.schema.json) (`https://verifiedmark.westness.cc/schemas/oracle-mcp.v0.5.schema.json`)

This document separates two distinct machine interfaces:

1. **Verification Report JSON Schema (Normative for CLI `--json` and Oracle Outputs):** Defines the exact JSON shape for verification verdicts, pipeline stages, diagnostics, and counterexample witnesses referenced by [`SPEC.md` Section 12](./SPEC.md#12-verification-pipeline--diagnostic-contract). Any CI reporter, IDE extension, or coding agent can parse reports from any VerifiedMark verifier identically.
2. **MCP Agent Oracle Interface (Optional Companion Convention):** Defines a portable set of read-only/verification Model Context Protocol (MCP) tools for toolchains that choose to expose a live verification server. MCP is **not** required for `verifiedmark-core/0.5` conformance (CLI-only and compiler/analyzer-integrated verifiers remain fully conformant).

---

## 1. Verification Report JSON Contract (`verifiedmark-report/0.5`)

Conforming machine-readable verification outputs **MUST** validate against [`schemas/verify-report.v0.5.schema.json`](./schemas/verify-report.v0.5.schema.json). Published `verifiedmark-report/0.2`, `0.3`, and `0.4` reports remain valid for earlier verifiers and federated child `reports`.

### 1.1 Passing Report Example

```json
{
  "schema_version": "verifiedmark-report/0.5",
  "profile": "verifiedmark-dotnet/0.5",
  "tool": { "name": "floorplan", "version": "0.7.0" },
  "passed": true,
  "stage": "ok",
  "message": "Verified 5 spec(s): 47 Z3 proof(s) proved, 63 example row(s) passed, 1 state machine(s) verified.",
  "summary": {
    "specs_checked": 5,
    "proofs_proved": 47,
    "proofs_cached": 42,
    "examples_checked": 63,
    "state_machines_verified": 1,
    "unchecked_exports": 0,
    "stub_checks": { "count": 5, "total": 5 },
    "branch_coverage": { "count": 42, "total": 45 },
    "mutation_completeness": { "count": 38, "total": 40 }
  },
  "diagnostics": []
}
```

### 1.2 Failing Report with Counterexample Witness

```json
{
  "schema_version": "verifiedmark-report/0.5",
  "profile": "verifiedmark-dotnet/0.5",
  "tool": { "name": "floorplan", "version": "0.6.0" },
  "passed": false,
  "stage": "proof",
  "message": "Z3 found a counterexample violating postcondition on ClampWithCap.",
  "diagnostics": [
    {
      "stage": "proof",
      "severity": "error",
      "spec": "Inventory/CapRules.cs.v.md",
      "target": "ClampWithCap",
      "message": "Z3 found a counterexample violating postcondition: (=> (and cap.HasValue (> qty cap.Value)) (= result cap.Value))",
      "witness": {
        "kind": "smt",
        "inputs": {
          "qty": 50,
          "cap.HasValue": true,
          "cap.Value": 10
        },
        "actual": 50
      }
    }
  ]
}
```

### 1.3 Normative Rules

1. **Inconsistency Forbidden:** When `passed` is `false`, `diagnostics` **MUST** contain at least one item. When `passed` is `true`, `diagnostics` **MUST NOT** contain any `error`-severity items.
2. **Canonical Pipeline Stages:** Diagnostic `stage` values **MUST** use the canonical Core stage names (`parse`, `dependencies`, `check`, `capabilities`, `export`, `proof`, `budget`, `scenario`, `simulate`, `vacuity`, `coverage`, `mutation`), plus `tool` exclusively for environment/infrastructure failures (such as a missing Z3 solver binary or unreadable directory).
3. **Diagnostic Spans & Source Files (LSP Compatibility):** When reporting diagnostics for IDE/LSP consumers, `file` **SHOULD** be supplied whenever the diagnostic originates in a file distinct from `spec` (such as an implementation or endpoint file). `line` and `end_line` are 1-based inclusive line numbers; `column` (1-based inclusive start) and `end_column` (1-based exclusive end) are measured in UTF-16 code units for direct LSP compatibility. Whenever `end_line` is present alongside `line`, `end_line >= line` **MUST** hold.
4. **Vacuity & Completeness Telemetry:** Verifiers running Stage 10 (`vacuity`) emit `summary.stub_checks` (`{ count, total }`, `count <= total`) and `summary.unchecked_exports` (count of `- Unchecked:` exports). Tools supporting opt-in branch coverage or mutation testing **SHOULD** emit `summary.branch_coverage` and `summary.mutation_completeness` as `{ count, total }` non-negative integer pairs with `count <= total` (`count` = covered branches or killed mutants). Percentage is intentionally omitted to prevent drift; consumers deriving an integer percentage compute `100` when `total == 0` or `floor(count * 100 / total)`.
5. **Federated Workspace Reports:** An orchestrator verifying a multi-language workspace **MAY** emit a single top-level `verifiedmark-report/0.5` object with `reports` containing the deterministic array of child per-profile reports (`verifiedmark-report/0.5`, `verifiedmark-report/0.4`, `verifiedmark-report/0.3`, or `verifiedmark-report/0.2`, setting top-level `passed` to `true` iff every child report passed and zero error diagnostics exist).
6. **Decoded Witnesses:** Witnesses live strictly on `diagnostics[].witness`. Counterexample `witness.inputs` **SHOULD** decode solver-internal representations back to host language values (signed integers from bit-vectors, enum member names from discriminants) and **MUST** include `witness.seed` whenever a `fuzz`, `scenario`, or `simulate` gate fails.
7. **Content Digests, Structured Federation Evidence & Attestation Sidecars:** When emitting a report for cross-profile `## Imports` trust propagation (`SPEC.md` §10.4), verifiers **SHOULD** populate `digests` (mapping each verified relative specification path to `sha256:<64 hex>` or `blake3:<64 hex>`) and `evidence` (an array of per-subject records binding `spec`, `spec_digest`, `core`, `profile`, resolved `effective_policy` including defaults, `checked_inputs`, optional executable `artifact` `{ path, digest, abi }`, and boolean `eligible`). Within `effective_policy.permissions`, `capabilities` and `denied` **SHOULD** be disjoint (`denied` takes precedence), and consumers **MUST** treat `mode: "only"` with `["pure"]` or `[]` equivalently as the empty capability set. For concrete `## Behavior` subjects, `checked_inputs` **MUST** include the verified implementation artifact(s) and active manifests (resolved workspace-confined relative to workspace root, falling back to spec directory when verified standalone); spec-only `## Interface` subjects **MAY** emit `{}`. Consumers selecting a subject from an aggregate report **MUST** validate `passed == true`, `eligible == true`, exact digest matches, and policy compatibility together, failing closed if evidence is missing, ambiguous, stale, or ineligible. Standalone persisted attestation reports use the sibling filename convention `<spec>.verified.json`.
8. **Open Profile Telemetry:** Profile- or tool-specific metrics (such as WebAssembly byte sizes, fuel counts, arena usage, or cache locations) **MUST** live under `extensions` rather than adding undeclared top-level keys.

---

## 2. Optional MCP Agent Oracle Interface (`verifiedmark-oracle-mcp/0.5`)

Toolchains exposing an MCP server (such as `terrane mcp`, `dotnet fp mcp`, or `cargo plimsoll mcp`) **SHOULD** expose the four canonical read-only/verification tools defined in [`schemas/oracle-mcp.v0.5.schema.json`](./schemas/oracle-mcp.v0.5.schema.json):

| Tool Name | Purpose | Output Contract |
| :--- | :--- | :--- |
| `verifiedmark_verify` | Run the full verification pipeline on a spec file or directory. | `verify-report.v0.5.schema.json` |
| `verifiedmark_prove_fn` | Fast inner-loop SMT proof check for a single function or subset of functions. | `verify-report.v0.5.schema.json` |
| `verifiedmark_parse` | Parse a spec file or inline Markdown into a structured AST without running SMT solvers. | `verifiedmark-ast/0.5` (`passed`, `spec`, `diagnostics`) |
| `verifiedmark_guide` | Return the version-locked Core + Profile authoring reference for coding agents. | `{ profile, topic, markdown }` |

### 2.1 Protocol & Agent-Loop Semantics

1. **Verification results:** When verification fails (`parse`, `capabilities`, `proof`, `scenario`, `vacuity`, etc.), `verifiedmark_verify` and `verifiedmark_prove_fn` **MUST** return a normal MCP tool result conforming to `verify-report.v0.5.schema.json` with `"passed": false` and diagnostics. Include a concrete witness when the verifier refutes an obligation and obtains a counterexample. An inconclusive solver result carries a diagnostic identifying the unfinished obligation and the reason when known. Reserve MCP/JSON-RPC errors for malformed tool arguments, unknown tools, or I/O failures.
2. **Read-Only & Sandboxed:** The four canonical oracle tools **MUST NOT** mutate repository files or execute unguarded host I/O outside sandboxed/virtualized test runners.
3. **Deterministic Responses:** Identical inputs and seeds **MUST** produce deterministic diagnostics and witnesses across invocations.
4. **Profile-Specific Tools Permitted:** Toolchains **MAY** register additional ecosystem-specific tools alongside the canonical four (for example, Terrane's `terrane_graph_put` / `terrane_std_catalog` or Floorplan's `floorplan_init`), and **MAY** alias existing tool names (such as `terrane_verify_file` → `verifiedmark_verify`) for backward compatibility.

### 2.2 Optional inputs and profile negotiation

The canonical schemas describe the shared tool arguments. Optional arguments
such as `implementation_path`, `overflow`, and `seed` are available when
the server can honor them under the profile, the checked spec, and its
inherited limits. The server can omit unsupported optional arguments from the
tool's advertised `inputSchema` while keeping its required inputs and output
contract. Clients discover accepted arguments through `tools/list`.

An argument that the server cannot honor is an invalid tool argument. For
example, a Python server that always checks the adjacent source and uses
declared seeds can advertise neither `implementation_path` nor `seed`.
Advertised overrides still obey the normal verification rules, including
monotonic narrowing. See the [MCP tool discovery protocol](https://modelcontextprotocol.io/specification/2025-11-25/server/tools#listing-tools).
