"""Typed AST models for VerifiedMark Core v0.5 specifications."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Diagnostic:
    """Single deterministic VerifiedMark diagnostic matching verify-report.v0.2."""

    stage: str
    message: str
    severity: str = "error"
    code: str | None = None
    spec: str | None = None
    file: str | None = None
    target: str | None = None
    line: int | None = None
    column: int | None = None
    end_line: int | None = None
    end_column: int | None = None
    witness: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "stage": self.stage,
            "severity": self.severity,
            "message": self.message,
        }
        if self.code is not None:
            out["code"] = self.code
        if self.spec is not None:
            out["spec"] = self.spec
        if self.file is not None:
            out["file"] = self.file
        if self.target is not None:
            out["target"] = self.target
        if self.line is not None:
            out["line"] = self.line
        if self.column is not None:
            out["column"] = self.column
        if self.end_line is not None:
            out["end_line"] = self.end_line
        if self.end_column is not None:
            out["end_column"] = self.end_column
        if self.witness is not None:
            out["witness"] = self.witness
        return out


@dataclass(frozen=True)
class SpecPermissions:
    mode: str = "unspecified"
    capabilities: list[str] = field(default_factory=list)
    denied: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "mode": self.mode,
            "capabilities": list(self.capabilities),
        }
        if self.denied:
            out["denied"] = list(self.denied)
        return out


@dataclass(frozen=True)
class SpecLimits:
    overflow: str = "unbounded"
    directives: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "overflow": self.overflow,
            "directives": dict(self.directives),
        }


@dataclass(frozen=True)
class SpecConstant:
    name: str
    raw_value: str
    line: int

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "raw_value": self.raw_value, "line": self.line}


@dataclass(frozen=True)
class SpecInvariant:
    type_name: str
    expression: str
    line: int

    def to_dict(self) -> dict[str, Any]:
        return {"type_name": self.type_name, "expression": self.expression, "line": self.line}


@dataclass(frozen=True)
class SpecImplements:
    """Many-to-many interface conformance declaration from '## Implements'."""

    interface: str
    line: int
    target: str | None = None

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "interface": self.interface,
            "line": self.line,
        }
        if self.target is not None:
            out["target"] = self.target
        return out


@dataclass(frozen=True)
class SpecImport:
    """Cross-module or cross-profile spec import declaration from '## Imports'."""

    path: str
    line: int
    alias: str | None = None
    allow: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "path": self.path,
            "line": self.line,
        }
        if self.alias is not None:
            out["alias"] = self.alias
        if self.allow:
            out["allow"] = list(self.allow)
        return out


@dataclass(frozen=True)
class SpecBinding:
    interface: str
    implementation: str
    line: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "interface": self.interface,
            "implementation": self.implementation,
            "line": self.line,
        }


@dataclass(frozen=True)
class SpecParameter:
    name: str
    type: str

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "type": self.type}


@dataclass(frozen=True)
class SpecContract:
    kind: str
    expression: str
    line: int
    condition: str | None = None

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "kind": self.kind,
            "expression": self.expression,
            "line": self.line,
        }
        if self.condition is not None:
            out["condition"] = self.condition
        return out


@dataclass
class SpecExampleTable:
    headers: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"headers": list(self.headers), "rows": [list(r) for r in self.rows]}


@dataclass
class SpecCase:
    label: str
    bindings: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"label": self.label, "bindings": dict(self.bindings)}


@dataclass(frozen=True)
class SpecScenarioStep:
    kind: str
    expression: str

    def to_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, "expression": self.expression}


@dataclass
class SpecScenario:
    label: str
    steps: list[SpecScenarioStep] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"label": self.label, "steps": [s.to_dict() for s in self.steps]}


@dataclass
class SpecFuzz:
    runs: int
    generators: dict[str, str] = field(default_factory=dict)
    properties: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "runs": self.runs,
            "generators": dict(self.generators),
            "properties": list(self.properties),
        }


@dataclass(frozen=True)
class SpecSimulateBinding:
    """Immutable simulation-local binding (`let name = expr`) inside #### Simulate."""

    name: str
    expression: str
    line: int

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "expression": self.expression, "line": self.line}


@dataclass
class SpecSimulate:
    seeds: int
    seed_start: int = 1
    properties: list[str] = field(default_factory=list)
    given: list[str] = field(default_factory=list)
    faults: list[str] = field(default_factory=list)
    bindings: list[SpecSimulateBinding] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "seeds": self.seeds,
            "seed_start": self.seed_start,
            "properties": list(self.properties),
        }
        if self.given:
            out["given"] = list(self.given)
        if self.faults:
            out["faults"] = list(self.faults)
        if self.bindings:
            out["bindings"] = [b.to_dict() for b in self.bindings]
        return out


@dataclass
class SpecStateMachine:
    mermaid: str
    target_method: str | None = None
    terminal_check: str | None = None
    accepted_variant: str | None = None
    rejected_variant: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_method": self.target_method,
            "terminal_check": self.terminal_check,
            "accepted_variant": self.accepted_variant,
            "rejected_variant": self.rejected_variant,
            "mermaid": self.mermaid,
        }


@dataclass(frozen=True)
class SpecSequenceParticipant:
    """Mermaid sequenceDiagram participant declaration (`participant Alias [as module/path]`)."""

    alias: str
    target: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {"alias": self.alias, "target": self.target}


@dataclass
class SpecSequence:
    label: str
    mermaid: str
    seed: int | None = None
    participants: list[SpecSequenceParticipant] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {"label": self.label, "mermaid": self.mermaid}
        if self.seed is not None:
            out["seed"] = self.seed
        if self.participants:
            out["participants"] = [p.to_dict() for p in self.participants]
        return out


@dataclass(frozen=True)
class SpecExpectFailure:
    stage: str
    contains: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {"stage": self.stage, "contains": self.contains}


@dataclass
class SpecFunction:
    name: str
    parameters: list[SpecParameter]
    return_type: str
    line: int
    unchecked_reason: str | None = None
    contracts: list[SpecContract] = field(default_factory=list)
    examples: SpecExampleTable | None = None
    cases: list[SpecCase] = field(default_factory=list)
    scenarios: list[SpecScenario] = field(default_factory=list)
    fuzz: list[SpecFuzz] = field(default_factory=list)
    simulate: list[SpecSimulate] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "name": self.name,
            "parameters": [p.to_dict() for p in self.parameters],
            "return_type": self.return_type,
            "line": self.line,
            "contracts": [c.to_dict() for c in self.contracts],
            "examples": self.examples.to_dict() if self.examples is not None else None,
            "cases": [c.to_dict() for c in self.cases],
            "scenarios": [s.to_dict() for s in self.scenarios],
            "fuzz": [f.to_dict() for f in self.fuzz],
            "simulate": [s.to_dict() for s in self.simulate],
        }
        if self.unchecked_reason is not None:
            out["unchecked_reason"] = self.unchecked_reason
        return out


@dataclass
class SpecDocument:
    name: str
    description: str = ""
    document_kind: str = "manifest"
    permissions: SpecPermissions = field(default_factory=SpecPermissions)
    limits: SpecLimits = field(default_factory=SpecLimits)
    constants: list[SpecConstant] = field(default_factory=list)
    invariants: list[SpecInvariant] = field(default_factory=list)
    implements: list[SpecImplements] = field(default_factory=list)
    imports: list[SpecImport] = field(default_factory=list)
    bindings: list[SpecBinding] = field(default_factory=list)
    functions: list[SpecFunction] = field(default_factory=list)
    state_machines: list[SpecStateMachine] = field(default_factory=list)
    sequences: list[SpecSequence] = field(default_factory=list)
    topology: str | None = None
    expect_failure: SpecExpectFailure | None = None
    profile_sections: dict[str, list[str]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "name": self.name,
            "description": self.description,
            "document_kind": self.document_kind,
            "permissions": self.permissions.to_dict(),
            "limits": self.limits.to_dict(),
            "constants": [c.to_dict() for c in self.constants],
            "invariants": [i.to_dict() for i in self.invariants],
            "implements": [imp.to_dict() for imp in self.implements],
            "imports": [imp.to_dict() for imp in self.imports],
            "bindings": [b.to_dict() for b in self.bindings],
            "functions": [f.to_dict() for f in self.functions],
            "state_machines": [sm.to_dict() for sm in self.state_machines],
            "sequences": [seq.to_dict() for seq in self.sequences],
            "topology": self.topology,
            "expect_failure": (
                self.expect_failure.to_dict() if self.expect_failure is not None else None
            ),
        }
        if self.profile_sections:
            out["profile_sections"] = {k: list(v) for k, v in self.profile_sections.items()}
        return out
