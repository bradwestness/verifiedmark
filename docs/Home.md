<p align="center">
  <img src="https://raw.githubusercontent.com/bradwestness/verifiedmark/main/assets/seal.svg" alt="VerifiedMark Crimson Wax Seal" width="140" />
</p>

# VerifiedMark Wiki

Welcome to the official documentation for **VerifiedMark** — an open, language- and runtime-agnostic specification for **mechanically verifiable Markdown specifications**.

> Read the formatted academic whitepaper at **[verifiedmark.westness.cc](https://verifiedmark.westness.cc/)**.

## Architecture

VerifiedMark separates **what must hold** from **how a given runtime proves it**:

1. **Core Specification ([[Core Specification (v0.3 Draft)|Core-Specification]]):** Portable GitHub Flavored Markdown syntax covering `## Permissions`, `## Limits` (`Overflow: checked | unbounded | bv`), `## Constants`, `## Invariants`, `## Behavior` (`Given` / `When` / `Returns`), `## Interface` / `## Implements` / `## Bindings` / `## Imports`, inline GFM tables, `#### Case` + `@file(...)`, `#### Fuzz`, `#### Simulate`, executable Mermaid diagrams (`stateDiagram-v2`, `sequenceDiagram`, `flowchart`), `## Tests` + `## Expect Failure`, and the anti-cheat verification oracle contract.
2. **Canonical Ecosystem Profiles ([[Extension Guide|Extension-Guide]]):** Tool-agnostic language and runtime profiles hosted in `profiles/` so every verifier in an ecosystem shares one portable spec format:
   - [[WebAssembly Profile (`verifiedmark-wasm/0.3` draft)|WebAssembly-Profile]]
   - [[.NET / C# Profile (`verifiedmark-dotnet/0.3` draft)|DotNet-Profile]]
   - [[Rust Profile (`verifiedmark-rust/0.3` draft)|Rust-Profile]]
   - [[Python Profile (`verifiedmark-python/0.2` draft)|Python-Profile]]
   - [[Go Profile (`verifiedmark-go/0.2` draft)|Go-Profile]]
   - [[TypeScript Profile (`verifiedmark-ts/0.2` draft)|TypeScript-Profile]]
3. **Reference Parser & Implementing Toolchains:**
   - **[`verifiedmark` (Python Reference CLI)](https://github.com/bradwestness/verifiedmark/tree/main/src/verifiedmark)** (`*.v.md`) — Zero-dependency, solver-agnostic pure-stdlib Python `>= 3.10` reference Core `v0.3` draft parser, structural linter (`verifiedmark check`), canonical AST serializer (`parse`), and `verifiedmark-report/0.2` & `0.3` validator (`validate-report`)
   - **[Terrane](https://github.com/bradwestness/terrane)** proves and executes contracts for `*.trn.v.md` specs under `verifiedmark-wasm/0.2` and emits WebAssembly.
   - **[Floorplan](https://github.com/bradwestness/Floorplan)** verifies `*.cs.v.md` specs under `verifiedmark-dotnet/0.2` using Roslyn and Z3.
   - **[Plimsoll](https://github.com/bradwestness/plimsoll)** verifies Rust contracts and runs concrete cases through Cargo under `verifiedmark-rust/0.2`.
   - **[Antivenin](https://github.com/bradwestness/antivenin)** proves contracts and runs examples for ordinary Python modules paired with `*.py.v.md` specs under `verifiedmark-python/0.1`. [Core 0.2.0 conformance](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md)
   - **[Storeypole](https://storeypole.westness.cc/)** pairs `*.go.v.md` specs with Go source under `verifiedmark-go/0.1`, proves contracts with Z3, and generates native Go tests. [[Go Profile|Go-Profile]] · [Conformance](https://github.com/bradwestness/storeypole/blob/main/CONFORMANCE.md)
   - **[Portafilter](https://portafilter.westness.cc/)** pairs `*.js.v.md` and `*.ts.v.md` specs with checked JavaScript and TypeScript modules under `verifiedmark-ts/0.1`, proves contracts with Z3, and runs examples and simulations in Deno. [[TypeScript Profile|TypeScript-Profile]] · [Conformance](https://github.com/bradwestness/portafilter/blob/main/docs/core-conformance.md)

## Reference Index

- [[Core Specification (`v0.3` draft)|Core-Specification]]
- [[Profile & Extension Guide|Extension-Guide]]
- [[Machine Output & MCP Oracle Schema|Oracle-Schema]]
- [[Versioning & Compatibility Policy|Versioning]]
- [[WebAssembly Profile (`verifiedmark-wasm/0.3` draft)|WebAssembly-Profile]]
- [[.NET / C# Profile (`verifiedmark-dotnet/0.3` draft)|DotNet-Profile]]
- [[Rust Profile (`verifiedmark-rust/0.3` draft)|Rust-Profile]]
- [[Python Profile|Python-Profile]]
- [[Go Profile|Go-Profile]]
- [[TypeScript Profile|TypeScript-Profile]]
- [[Conformance Suite|Conformance]]
- [[Reference Implementations and Release Readiness|Reference-Implementations]], including shared proof, counterexample, and installed CLI checks
