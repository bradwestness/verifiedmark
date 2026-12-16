"""VerifiedMark Core v0.1 zero-dependency reference parser, linter, and report validator."""

from __future__ import annotations

from verifiedmark.model import (
    Diagnostic,
    SpecBinding,
    SpecCase,
    SpecConstant,
    SpecContract,
    SpecDocument,
    SpecExampleTable,
    SpecExpectFailure,
    SpecFunction,
    SpecFuzz,
    SpecInvariant,
    SpecLimits,
    SpecParameter,
    SpecPermissions,
    SpecScenario,
    SpecScenarioStep,
    SpecSequence,
    SpecSimulate,
    SpecStateMachine,
)
from verifiedmark.parser import (
    CORE_H2,
    PROFILE_EXTRA_H2,
    PROFILE_IDS,
    ParseError,
    ParseResult,
    infer_profile_from_path,
    parse_document,
    parse_spec,
)
from verifiedmark.report import (
    AST_SCHEMA_VERSION,
    REPORT_SCHEMA_VERSION,
    build_report,
    validate_report,
)

__version__ = "0.1.0"

__all__ = [
    "AST_SCHEMA_VERSION",
    "CORE_H2",
    "Diagnostic",
    "PROFILE_EXTRA_H2",
    "PROFILE_IDS",
    "ParseError",
    "ParseResult",
    "REPORT_SCHEMA_VERSION",
    "SpecBinding",
    "SpecCase",
    "SpecConstant",
    "SpecContract",
    "SpecDocument",
    "SpecExampleTable",
    "SpecExpectFailure",
    "SpecFunction",
    "SpecFuzz",
    "SpecInvariant",
    "SpecLimits",
    "SpecParameter",
    "SpecPermissions",
    "SpecScenario",
    "SpecScenarioStep",
    "SpecSequence",
    "SpecSimulate",
    "SpecStateMachine",
    "__version__",
    "build_report",
    "infer_profile_from_path",
    "parse_document",
    "parse_spec",
    "validate_report",
]
