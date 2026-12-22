# VerifiedMark Core v0.5 Conformance Corpus

This directory contains portable, profile-independent VerifiedMark fixtures (`*.v.md`) and profile specimens (`*.wasm.v.md`, `*.cs.v.md`, `*.rs.v.md`, `*.py.v.md`, `*.go.v.md`, `*.ts.v.md`, `*.js.v.md`) exercising [`SPEC.md`](../SPEC.md):

- `valid/` (`*.v.md`) — Conforming VerifiedMark Core documents that every Core parser MUST accept.
- `invalid/` (`*.v.md`) — Malformed or unsound documents that every conforming parser MUST reject explicitly.
- `profiles/` (`*.wasm.v.md`, `*.cs.v.md`, `*.rs.v.md`, `*.py.v.md`, `*.go.v.md`, `*.ts.v.md`, `*.js.v.md`) — Canonical ecosystem profile fixtures.
- `reports/` (`*.json`) — Valid and invalid `verifiedmark-report/0.2`, `verifiedmark-report/0.3`, `verifiedmark-report/0.4`, and `verifiedmark-report/0.5` JSON fixtures.
- `execution/` — Shared Core contracts with native sources for verification through the public CLIs.

Run the structural conformance validator locally:

```bash
python3 scripts/validate-conformance.py
```

## Shared execution

From the repository root, supply a profile and the verifier command up to its
JSON flag. Resolve local binaries to absolute paths. The runner creates a
fresh workspace for each case, validates the emitted `verifiedmark-report/0.2`
report, checks a proved contract and three executed examples, then changes
the native comparison and requires a proof failure with input `7`.

```sh
python3 scripts/check-shared-execution.py go storeypole verify --json
python3 scripts/check-shared-execution.py rust cargo plimsoll verify --json
python3 scripts/check-shared-execution.py --wide go storeypole verify --json
python3 scripts/check-shared-execution.py --probe-fuzz go storeypole verify --json
python3 scripts/check-shared-execution.py --probe-gates go storeypole verify --json
```

Other modes are `wasm`, `dotnet`, `python`, `typescript`, and `javascript`.
The `--wide` check moves the boundary to `9007199254740993` and requires
that exact signed integer in the counterexample. The fuzz probe prints each verdict and witness for comparison under Core 0.2
[issue #43](https://github.com/bradwestness/verifiedmark/issues/43). The gate
probe adds an unlisted function to check spec-driven visibility. It keeps the
implementation and proof unchanged for wrong-example and false-simulation
cases and pairs a failed import with a proof defect to observe which gate
runs first. The
[release-readiness matrix](https://github.com/bradwestness/verifiedmark/wiki/Reference-Implementations)
records the installed versions and observed results.

### Wasm to TypeScript federation

```sh
python3 scripts/check-shared-execution.py wasm-to-typescript /path/to/terrane /path/to/portafilter
```

Terrane proves the producer contract and emits the Wasm module. The runner
acts as a trusted local orchestrator and records the verified spec's digest
and the emitted artifact digest using Portafilter's report extension.
Portafilter must prove and execute the imported function. It must also reject
a missing receipt, changed spec bytes, and a replacement artifact of the
same ABI. The next report draft tracks shared artifact and policy evidence.
[Federation proposal](https://github.com/bradwestness/verifiedmark/pull/72)

## Python profile

The [Python profile](../profiles/python.md) uses `profiles/python/*.py.v.md`
with adjacent Python implementations. `python-verdicts.json` records expected
verdicts for these vectors and their negative cases. The reference parser checks
structural validity. Antivenin checks the implementation and exercises proof
and scenario verdicts with Z3 and its deterministic runner. [Antivenin conformance audit](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md)

## Go profile

The [Go profile](../profiles/go.md) (`verifiedmark-go/0.1`) has paired Go sources under `profiles/go/` and `profile-invalid/go/`. `go-verdicts.json` records the expected `passed` and `stage` fields for each report. The reference CLI checks the Markdown structure. To check binding, capability, proof, and example execution, use Go 1.26 or newer, Z3, and a Storeypole binary implementing `verifiedmark-go/0.1`.

```sh
python3 scripts/check-go-verdicts.py /path/to/storeypole
```

The runner copies each source and specification into a fresh Go module so each verdict comes from one fixture.

## TypeScript profile

The [TypeScript profile](../profiles/typescript.md) (`verifiedmark-ts/0.1`) has paired TypeScript and checked JavaScript sources. `typescript-verdicts.json` records the expected execution results, including checked JavaScript BigInt simulations, immutable optional records, unguarded optional payload refutation, failing BigInt simulations, and unlisted export rejection. The reference checker validates Markdown structure. Run the pairs through Portafilter to check their execution verdicts.
