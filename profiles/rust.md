# VerifiedMark Rust Profile (`verifiedmark-rust/0.1`)

**Status:** Working Draft `v0.1` (Canonical Language Profile)  
**Profile ID:** `verifiedmark-rust/0.1`  
**Core Baseline:** [VerifiedMark Core `v0.1` (Level 1 & Level 2)](../SPEC.md)  
**Extension Rules:** [Profile & Extension Guide](../EXTENSIONS.md)

The **Rust Profile** (`verifiedmark-rust/0.1`) defines standard, tool-agnostic VerifiedMark extensions for idiomatic stable Rust applications and libraries—mapping fixed-width signed and unsigned integers, `Option<T>`, `Result<T, E>`, payload `enum`s, explicit checked/saturating/wrapping arithmetic, panic-freedom proof obligations, `&mut` borrow invariants with `old(...)`, deterministic capability confinement (`no_std`, zero `unsafe` by default, zero ambient `RandomState` `HashMap`), and standard Rust module/crate PR diff-hiding conventions onto VerifiedMark Core `v0.1`.

Implementing toolchains (such as [Plimsoll](https://github.com/bradwestness/plimsoll)) bind this profile to concrete Cargo subcommands, `syn`/compiler analyzers, proc-macro test generators, Z3 proof caches, and MCP oracle servers.

---

## 1. Profile Identity & File Conventions

| Property | Normative Specification |
| :--- | :--- |
| **Profile ID** | `verifiedmark-rust/0.1` |
| **Core Baseline** | `verifiedmark-core/0.1` (Level 1 & Level 2) |
| **Specification File Suffix** | `*.rs.v.md` |
| **Manifest Convention** *(optional)* | `_crate.rs.v.md` (crate root) and `_mod.rs.v.md` (module directory) with monotonic permission and limit ceilings |
| **Implementation Artifact** | `<name>.rs` (standard Rust module paired directly beside `<name>.rs.v.md`, with zero `#[path]` or runtime attribute ceremony) |
| **PR Diff Hygiene** | Mark verified core crates or directories `linguist-generated=true` in `.gitattributes` (e.g., `crates/*-core/src/**/*.rs linguist-generated=true` or `src/verified/**/*.rs linguist-generated=true`) so PR review focuses on `*.rs.v.md`. |
| **Analyzer Coverage Rule** | Conforming verifiers MUST inspect paired `<name>.rs` implementations at full strictness; `#[allow(...)]` or `#![allow(...)]` attributes MUST NOT bypass capability, `unsafe`, or contract checks. |

All non-negotiable invariants from [`EXTENSIONS.md`](../EXTENSIONS.md) apply strictly.

---

## 2. Rust Host Types & SMT Semantics (Extension Point 2.1)

In addition to Core portable types (`bool`, `i32`, `int`/`i64`, `float`/`f64`, `bytes`/`text`/`string`/`str`, `unit`/`()`, structs, enums), `verifiedmark-rust/0.1` defines exact SMT-LIB2 semantics for idiomatic Rust types:

| Rust / Spec Type | SMT-LIB2 Theory | Notes |
| :--- | :--- | :--- |
| `i8`, `i16`, `i32`, `i64`, `i128` | `Int` (bounded to `[-2^(N-1), 2^(N-1)-1]` under `Overflow: checked`) or `(_ BitVec N)` under `Overflow: bv` | Explicit fixed-width signed integers. |
| `u8`, `u16`, `u32`, `u64`, `u128` | `Int` (bounded to `[0, 2^N-1]` under `Overflow: checked`) or `(_ BitVec N)` under `Overflow: bv` | Unsigned subtraction MUST prove `lhs >= rhs` under `Overflow: checked`. |
| `isize`, `usize` | Target-width signed/unsigned integer | Governed by `- Pointer width: 64 \| 32 \| portable` under `## Limits` (default `64`; `portable` proves safety for both 32-bit and 64-bit targets). |
| `NonZeroI*`, `NonZeroU*` | Integer with implicit invariant `val != 0` | `!= 0` is automatically assumed on entry and proved on construction. |
| `char` | Unicode Scalar Value (`0..=0xD7FF` or `0xE000..=0x10FFFF`) | Never a UTF-16 surrogate code unit. |
| `&str`, `String` | SMT-LIB2 `String` / UTF-8 byte sequence | `len(s)` denotes UTF-8 **byte length** (matching Rust `str::len()`). Supports `starts_with(s, p)`, `ends_with(s, p)`, `contains(s, p)`, and `is_ascii(s)`. Slicing `&s[a..b]` MUST prove `0 <= a <= b <= len(s)` and UTF-8 char-boundary safety. |
| `&[u8]`, `Vec<u8>`, `[T; N]`, `&[T]` | Indexed sequence with `len(x)` and `load(x, i)` | Indexing `x[i]` MUST emit `0 <= i < len(x)` proof obligation. |
| `Option<T>` | Scalarized `(is_some: Bool, value: Sort(T))` or SMT datatype | Contracts support `x is Some`, `x is None`, `x == None`, `x == Some(v)`, and guarded `unwrap(x)` / `unwrap_or(x, d)`. |
| `Result<T, E>` | Scalarized `(is_ok: Bool, ok: Sort(T), err: Sort(E))` or SMT datatype | Contracts support `x is Ok`, `x is Err`, `x == Ok(v)`, `x == Err(e)`, and guarded `unwrap(x)` / `unwrap_err(x)`. |
| Payload `enum` / `struct` / tuple struct / tuple `(A, B)` | Algebraic datatype or scalarized fields | Supports named fields (`order.subtotal`), tuple/newtype fields (`cents.0`, `pair.0`), `match`, `if let`, `let ... else`, range patterns (`0..=10`), and `?` early-return propagation. |
| `&T`, `&mut T`, `&self`, `&mut self` | Value + post-state binding (`old(x)`) | Rust's borrow checker statically guarantees `&mut` exclusivity (aliasing freedom); `## Invariants` on `T` are assumed on entry and proved on exit for all `&mut` parameters and returned `T` values. |

### 2.1 Explicit Rust Arithmetic & Panic-Freedom Soundness Rules

When verifying Rust implementations, a conforming `verifiedmark-rust/0.1` verifier MUST uphold Rust's exact runtime semantics:

1. **Plain Operators vs. Explicit Methods:**
   - Plain `+`, `-`, `*`, and unary `-` panic in debug builds on overflow/underflow. Under `- Overflow: checked` (default), every reachable plain arithmetic op MUST emit a path-sensitive non-overflow obligation.
   - Explicit `.checked_add/sub/mul/div/rem/neg/shl/shr` return `Option<T>` (`Some(v)` iff in range and divisor non-zero / shift `< width`, otherwise `None`) without triggering an overflow failure.
   - Explicit `.saturating_add/sub/mul` clamp to `[T::MIN, T::MAX]` (total).
   - Explicit `.wrapping_add/sub/mul/neg/shl/shr` compute exact two's-complement modulo `2^N` (with shift count masked by `bit_width - 1`) even when `- Overflow: checked` is active.
   - Explicit `.abs_diff(rhs)` computes total unsigned `|lhs - rhs|`.
2. **Shift Bounds:** Unlike C#, plain Rust `<<` and `>>` panic in debug builds whenever `rhs >= bit_width` (or `rhs < 0` for signed RHS). Plain shifts MUST emit a path-sensitive `0 <= rhs < bit_width` proof obligation under both `checked` and `bv` modes.
3. **Division & Remainder:** `/` and `%` MUST prove `rhs != 0` and, for signed integers, `!(lhs == T::MIN && rhs == -1)` along all reachable paths.
4. **Panic Freedom (`- Panic: forbid`, default):** Every reachable `.unwrap()`, `.expect(...)`, `slice[i]`, `panic!(...)`, `unreachable!(...)`, `todo!(...)`, `unimplemented!(...)`, and `assert!(...)` MUST emit a path-sensitive proof obligation requiring the panic path to be unreachable.
5. **Fail-Closed Lowering:** Unsupported Rust expressions, casts (`as` narrowing where exact semantics are unmodeled), unsafe blocks, or unverified external function calls MUST fail verification explicitly rather than being treated as unconstrained or vacuously proved.

---

## 3. Rust-Specific `## Limits` Directives (Extension Point 2.3)

Extends Core `## Limits` with panic-freedom, per-operand bit-vector mode, and pointer-width portability:

```markdown
## Limits
- Overflow: checked
- Panic: forbid
- Pointer width: portable
```

| Directive | Accepted Values | Default | Semantics |
| :--- | :--- | :--- | :--- |
| `- Overflow:` | `checked`, `unbounded` (`int`), `bv` (`wrapping`), `bv32`, `bv64` | `checked` | Under `bv`/`wrapping`, each integer operand is modeled as `(_ BitVec N)` matching its declared Rust width (`8..128`). |
| `- Panic:` | `forbid`, `allow` | `forbid` | When `forbid`, proves path-sensitive absence of panics (`unwrap`, indexing, `panic!`, `unreachable!`, `assert!`, div/shift panics). |
| `- Pointer width:` | `64`, `32`, `portable` | `64` | Governs `usize`/`isize` bounds; `portable` proves obligations under both 32-bit and 64-bit word sizes. |

Numeric/monotonic limits compose monotonically from ancestor `_crate.rs.v.md` / `_mod.rs.v.md` manifests: children MAY tighten (`allow -> forbid`, `64 -> portable`) and MUST NOT weaken.

---

## 4. Capability Confinement Contract (Extension Point 2.2)

### 4.1 Rust-Specific Capability Tokens

In addition to Core capabilities (`pure`/`none`, `alloc`, `io`, `console`, `clock`, `rng`, `async`, `fs`, `http`, `db`, `net`), `verifiedmark-rust/0.1` registers:

| Capability | Meaning |
| :--- | :--- |
| `unsafe` | Permits `unsafe` blocks, `unsafe fn`, `unsafe impl`, raw pointer dereferences, and FFI (`extern`). **Forbidden by default** in all verified modules regardless of other capabilities. |
| `env` | Process environment variables, CLI arguments, and working directory (`std::env::*`). |
| `process` | Subprocess spawning and process termination (`std::process::*`). |
| `threads` | OS thread spawning (`std::thread::*`). |

### 4.2 Static & Crate-Level Confinement Rules

For modules declaring `## Permissions` -> `- Only: \`pure\``, conforming Rust verifiers MUST statically forbid across verified module implementations:

1. **Zero `unsafe`:** Any `unsafe` token or `extern` FFI block (unless `unsafe` is explicitly permitted).
2. **Zero ambient `std` I/O or OS effects:** `std::fs`, `std::net`, `std::io`, `std::env`, `std::process`, `std::time`, `std::thread`, and stdout/stderr macros (`print!`, `println!`, `eprint!`, `eprintln!`, `dbg!`).
3. **Zero ambient global mutable state:** `static mut`, `thread_local!`, and `static` items containing interior mutability (`Atomic*`, `Mutex`, `RwLock`, `OnceLock`, `LazyLock`, `RefCell`, `Cell`).
4. **Zero ambient `RandomState` hashing:** `std::collections::HashMap` and `std::collections::HashSet` with default randomized hashers (`HashMap::new`, `HashMap::with_capacity`, `HashSet::new`, etc.) implicitly draw OS entropy (`rng`) and produce non-deterministic iteration order; `pure` modules MUST use deterministic ordered collections (`BTreeMap`, `BTreeSet`) or explicitly seeded hashers.
5. **Crate-level `#![no_std]` hardening (recommended):** When a dedicated core crate's `_crate.rs.v.md` declares `- Only: \`pure\`` (or `alloc`), verifiers SHOULD verify `#![no_std]` and `#![forbid(unsafe_code)]` plus audit `Cargo.toml` dependencies via optional `## Dependencies` ceilings.

---

## 5. Rust State Machine Verification Signatures (`## States` / `#### State Machine`)

In addition to Core's closed-world `stateDiagram-v2` rules (1-to-1 Rust `enum` completeness, determinism, reachability from `[*] --> Initial`, and dead-end/livelock soundness), `verifiedmark-rust/0.1` recognizes `- Verify: \`fn_name\`` under `## States` / `## State Machine` across idiomatic Rust transition signatures:

- `(State, State) -> bool`
- `(State, Event) -> bool`
- `(State, Event) -> Option<State>` *(`Some(next)` = accepted, `None` = rejected)*
- `(State, Event) -> Result<State, E>` *(`Ok(next)` = accepted, `Err(_)` = rejected)*
- `(State, Event) -> State` *(with `- Rejected:` or unchanged-state convention)*
- `(&mut State, Event) -> bool` or `(&mut State, Event) -> Result<(), E>`

---

## 6. Interfaces, Traits & Native Test Generation (Extension Point 2.5)

- **`## Interface` & `## Bindings`:** Map directly onto Rust `trait` definitions and concrete `impl` bindings, with behavioral subtyping verified via SMT contract overlay.
- **Native `cargo test` Integration:** Conforming toolchains SHOULD generate deterministic Rust `#[test]` functions from inline GFM example tables, `#### Case`, `#### Fuzz`, `#### State Machine`, and `#### Scenario` blocks (using trait-injected virtual host capabilities for stateful shells) alongside canonical `verifiedmark-report/0.1` JSON reports.

---

## 7. Known Implementations

- **[Plimsoll](https://github.com/bradwestness/plimsoll)** (`*.rs.v.md`, `cargo plimsoll`) — Stable Rust `syn` capability analyzer, proc-macro test generator, and Z3 verifier implementing `verifiedmark-core/0.1` (Level 1 & Level 2) + `verifiedmark-rust/0.1`.
