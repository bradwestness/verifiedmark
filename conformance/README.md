# VerifiedMark Core v0.2 Conformance Corpus

This directory contains portable, profile-independent VerifiedMark fixtures (`*.v.md`) and profile specimens (`*.wasm.v.md`, `*.cs.v.md`, `*.rs.v.md`, `*.py.v.md`) exercising [`SPEC.md`](../SPEC.md):

- `valid/` (`*.v.md`) — Conforming VerifiedMark Core documents that every Core parser MUST accept.
- `invalid/` (`*.v.md`) — Malformed or unsound documents that every conforming parser MUST reject explicitly.
- `profiles/` (`*.wasm.v.md`, `*.cs.v.md`, `*.rs.v.md`, `*.py.v.md`) — Canonical ecosystem profile fixtures.
- `reports/` (`*.json`) — Valid and invalid `verifiedmark-report/0.2` JSON fixtures.

Run the structural conformance validator locally:

```bash
python3 scripts/validate-conformance.py
```

The draft [Python profile](../profiles/python.md) uses `profiles/python/*.py.v.md`
with adjacent Python implementations. `python-verdicts.json` records expected
verdicts for these vectors and their negative cases. The reference parser checks
structural validity. Antivenin checks the implementation and exercises proof
and scenario verdicts with Z3 and its deterministic runner. [Antivenin conformance audit](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md)

The draft [TypeScript profile](../profiles/typescript.md) uses
`profiles/typescript/*.ts.v.md` with adjacent TypeScript implementations.
The reference checker accepts the two positive fixtures and the syntax of
`profile-invalid/typescript/unguarded.ts.v.md`. An execution verifier must
prove the positive fixtures and reject the unguarded optional payload at the
proof stage. Portafilter executes these vectors through its public CLI.
