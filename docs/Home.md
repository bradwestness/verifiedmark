<p align="center">
  <img src="https://raw.githubusercontent.com/bradwestness/verifiedmark/main/assets/seal.svg" alt="VerifiedMark Crimson Wax Seal" width="140" />
</p>

# VerifiedMark Wiki

Welcome to the official documentation for **VerifiedMark** — an open, language- and runtime-agnostic specification for **mechanically verifiable Markdown specifications**.

> Read the formatted academic whitepaper at **[verifiedmark.westness.cc](https://verifiedmark.westness.cc/)**.

## Architecture

VerifiedMark separates **what must hold** from **how a given runtime proves it**:

1. **Core Specification ([[Core Specification (v0.1)|Core-Specification]]):** Portable GitHub Flavored Markdown syntax covering `## Permissions`, `## Limits` (`Overflow: checked | unbounded`), `## Constants`, `## Invariants`, `## Behavior` (`Given` / `When` / `Returns`), inline GFM tables, `#### Case` + `@file(...)`, `#### Fuzz`, `#### Simulate`, executable Mermaid diagrams (`stateDiagram-v2`, `sequenceDiagram`, `flowchart`), `## Tests` + `## Expect Failure`, and the anti-cheat verification oracle contract.
2. **Canonical Ecosystem Profiles ([[Extension Guide|Extension-Guide]]):** Tool-agnostic language and runtime profiles hosted in `profiles/` so every verifier in an ecosystem shares one portable spec format:
   - [[WebAssembly Profile (`verifiedmark-wasm/0.1`)|WebAssembly-Profile]]
   - [[.NET / C# Profile (`verifiedmark-dotnet/0.1`)|DotNet-Profile]]
3. **Implementing Toolchains:** Concrete compilers, analyzers, and CLIs implementing VerifiedMark Core + a canonical Profile:
   - **[Terrane](https://github.com/bradwestness/terrane)** (`*.trn.v.md`) — `verifiedmark-core/0.1` (Level 2) + `verifiedmark-wasm/0.1`
   - **[Floorplan](https://github.com/bradwestness/Floorplan)** (`*.cs.v.md`) — `verifiedmark-core/0.1` (Level 1 & Level 2) + `verifiedmark-dotnet/0.1`

## Reference Index

- [[Core Specification (`v0.1`)|Core-Specification]]
- [[Profile & Extension Guide|Extension-Guide]]
- [[Machine Output & MCP Oracle Schema|Oracle-Schema]]
- [[WebAssembly Profile (`verifiedmark-wasm/0.1`)|WebAssembly-Profile]]
- [[.NET / C# Profile (`verifiedmark-dotnet/0.1`)|DotNet-Profile]]
- [[Conformance Suite|Conformance]]
