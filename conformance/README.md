# VerifiedMark Core v0.1 Conformance Corpus

This directory contains portable, profile-independent Markdown fixtures exercising [`SPEC.md`](../SPEC.md):

- `valid/` — Conforming VerifiedMark Core documents that every Core Level 1 / Level 2 parser MUST accept.
- `invalid/` — Malformed or unsound documents that every conforming parser MUST reject explicitly.

Run the structural conformance validator locally:

```bash
python3 scripts/validate-conformance.py
```
