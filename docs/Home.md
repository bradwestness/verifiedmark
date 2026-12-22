<p align="center">
  <img src="https://raw.githubusercontent.com/bradwestness/verifiedmark/main/assets/seal.svg" alt="VerifiedMark Crimson Wax Seal" width="140" />
</p>

# VerifiedMark Wiki

Welcome to the official documentation for **VerifiedMark** — an open, language- and runtime-agnostic specification for **mechanically verifiable Markdown specifications**.

> Read the formatted academic whitepaper at **[verifiedmark.westness.cc](https://verifiedmark.westness.cc/)**.

## Architecture

VerifiedMark separates **what must hold** from **how a given runtime proves it**:

1. **Core Specification ([[Core Specification (v0.5)|Core-Specification]]):** Portable GitHub Flavored Markdown syntax covering `## Permissions` (including `proc`), `## Limits` (`Overflow: checked | unbounded | bv`), `## Constants`, `## Invariants`, `## Behavior` (`Given` / `When` / `Returns`, `- Unchecked: \`<reason>\``, `forall`/`exists`/`count`/`permutation`, balanced `bool` coverage, trivial-stub vacuity), `## Interface` / `## Implements` / `## Bindings` / `## Imports`, inline GFM tables (with optional `stdin`/`stderr`), `#### Case` (`returns.<field>`, `after <param>`, `@file(...)`), `#### Fuzz`, `#### Simulate`, executable Mermaid diagrams (`stateDiagram-v2`, `sequenceDiagram`, `flowchart`), `## Tests` + `## Expect Failure`, and the anti-cheat full-count verification oracle contract.
2. **Canonical Ecosystem Profiles ([[Extension Guide|Extension-Guide]]):** Tool-agnostic language and runtime profiles hosted in `profiles/` so every verifier in an ecosystem shares one portable spec format:
   - [[WebAssembly Profile (`verifiedmark-wasm/0.5`)|WebAssembly-Profile]]
   - [[.NET / C# Profile (`verifiedmark-dotnet/0.5`)|DotNet-Profile]]
   - [[Rust Profile (`verifiedmark-rust/0.5`)|Rust-Profile]]
   - [[Python Profile (`verifiedmark-python/0.4`)|Python-Profile]]
   - [[Go Profile (`verifiedmark-go/0.4`)|Go-Profile]]
   - [[TypeScript Profile (`verifiedmark-ts/0.4`)|TypeScript-Profile]]
3. **Reference Parser & Implementing Toolchains:**
   - **[`verifiedmark` (Python Reference CLI)](https://github.com/bradwestness/verifiedmark/tree/main/src/verifiedmark)** (`*.v.md`) — Zero-dependency, solver-agnostic pure-stdlib Python `>= 3.10` reference Core `v0.5` parser, structural linter (`verifiedmark check`), canonical AST serializer (`parse`), and `verifiedmark-report/0.2`, `0.3`, `0.4`, & `0.5` validator (`validate-report`)
   - **[Terrane](https://github.com/bradwestness/terrane)** proves and executes contracts for `*.trn.v.md` specs under `verifiedmark-wasm/0.5` and emits WebAssembly.
   - **[Floorplan](https://github.com/bradwestness/Floorplan)** verifies `*.cs.v.md` specs under `verifiedmark-dotnet/0.5` using Roslyn and Z3.
   - **[Plimsoll](https://github.com/bradwestness/plimsoll)** verifies Rust contracts and runs concrete cases through Cargo under `verifiedmark-rust/0.5`.
   - **[Antivenin](https://github.com/bradwestness/antivenin)** proves contracts and runs examples for ordinary Python modules paired with `*.py.v.md` specs under `verifiedmark-python/0.4`. [Conformance](https://github.com/bradwestness/antivenin/blob/main/CONFORMANCE.md)
   - **[Storeypole](https://storeypole.westness.cc/)** pairs `*.go.v.md` specs with Go source under `verifiedmark-go/0.4`, proves contracts with Z3, and generates native Go tests. [[Go Profile|Go-Profile]] · [Conformance](https://github.com/bradwestness/storeypole/blob/main/CONFORMANCE.md)
   - **[Portafilter](https://portafilter.westness.cc/)** pairs `*.js.v.md` and `*.ts.v.md` specs with checked JavaScript and TypeScript modules under `verifiedmark-ts/0.4`, proves contracts with Z3, and runs examples and simulations in Deno. [[TypeScript Profile|TypeScript-Profile]] · [Conformance](https://github.com/bradwestness/portafilter/blob/main/docs/core-conformance.md)

## Reference Index

- [[Core Specification (`v0.5`)|Core-Specification]]
- [[Profile & Extension Guide|Extension-Guide]]
- [[Machine Output & MCP Oracle Schema|Oracle-Schema]]
- [[Versioning & Compatibility Policy|Versioning]]
- [[WebAssembly Profile (`verifiedmark-wasm/0.5`)|WebAssembly-Profile]]
- [[.NET / C# Profile (`verifiedmark-dotnet/0.5`)|DotNet-Profile]]
- [[Rust Profile (`verifiedmark-rust/0.5`)|Rust-Profile]]
- [[Python Profile|Python-Profile]]
- [[Go Profile|Go-Profile]]
- [[TypeScript Profile|TypeScript-Profile]]
- [[Conformance Suite|Conformance]]
- [[Reference Implementations and Release Readiness|Reference-Implementations]], including shared proof, counterexample, and installed CLI checks
