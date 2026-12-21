# VerifiedMark Rust Profile (`verifiedmark-rust/0.4`)

**Status:** Working Draft `v0.4` (Canonical Language Profile)  
**Profile ID:** `verifiedmark-rust/0.4`  
**Core Baseline:** `verifiedmark-core/0.4` ([`SPEC.md`](../SPEC.md))  
**Extension Rules:** [Profile & Extension Guide](../EXTENSIONS.md)

The **Rust Profile** (`verifiedmark-rust/0.4`) defines standard, tool-agnostic VerifiedMark extensions for idiomatic stable Rust applications and libraries—mapping fixed-width signed and unsigned integers, `Option<T>`, `Result<T, E>`, payload `enum`s, explicit checked/saturating/wrapping arithmetic, panic-freedom proof obligations, `&mut` borrow invariants with `old(...)`, deterministic capability confinement (`no_std`, zero `unsafe` by default, zero ambient `RandomState` `HashMap`), and standard Rust module/crate PR diff-hiding conventions onto VerifiedMark Core `v0.4`.

Implementing toolchains (such as [Plimsoll](https://github.com/bradwestness/plimsoll)) bind this profile to concrete Cargo subcommands, `syn`/compiler analyzers, proc-macro test generators, Z3 proof caches, and MCP oracle servers.

---

## 1. File Conventions & Analyzer Rules

| Property | Normative Specification |
| :--- | :--- |
| **Specification File Suffix** | `*.rs.v.md` |
| **Manifest Convention** *(optional)* | `_crate.rs.v.md` (crate root) and `_mod.rs.v.md` (module directory) |
| **Implementation Artifact** | `<name>.rs` (standard Rust module paired directly beside `<name>.rs.v.md`) |
| **PR Diff Hygiene** | Mark verified implementation crates or directories `linguist-generated=true` in `.gitattributes` (e.g., `crates/*-core/src/**/*.rs linguist-generated=true`). |
| **Analyzer Coverage Rule** | Conforming verifiers MUST inspect paired `<name>.rs` implementations at full strictness; `#[allow(...)]` or `#![allow(...)]` attributes MUST NOT bypass capability, `unsafe`, or contract checks. |

All non-negotiable invariants from [`EXTENSIONS.md`](../EXTENSIONS.md) apply strictly.

---

## 2. Rust Host Types & SMT Semantics

Extends [Core portable types](../SPEC.md#51-core-portable-types) with:

| Rust / Spec Type | SMT-LIB2 Theory | Notes |
| :--- | :--- | :--- |
| `i8`, `i16`, `i32`, `i64`, `i128` | `Int` (bounded to `[-2^(N-1), 2^(N-1)-1]` under `Overflow: checked`) or `(_ BitVec N)` under `Overflow: bv` | Explicit fixed-width signed integers. |
| `u8`, `u16`, `u32`, `u64`, `u128` | `Int` (bounded to `[0, 2^N-1]` under `Overflow: checked`) or `(_ BitVec N)` under `Overflow: bv` | Unsigned subtraction MUST prove `lhs >= rhs` under `Overflow: checked`. |
| `isize`, `usize` | Target-width signed/unsigned integer | Governed by `- Pointer width: 64 \| 32 \| portable` under `## Limits` (default `64`; `portable` proves safety for both 32-bit and 64-bit targets). |
| `NonZeroI*`, `NonZeroU*` | Integer with implicit invariant `val != 0` | `!= 0` is automatically assumed on entry and proved on construction. |
| `char` | Unicode Scalar Value (`0..=0xD7FF` or `0xE000..=0x10FFFF`) | Never a UTF-16 surrogate code unit. |
| `&str`, `String` | SMT-LIB2 `String` / UTF-8 byte sequence | `len(s)` denotes **UTF-8 byte length** (matching `str::len()`); see Core §6.3 for the portable string predicates and SMT-LIB2 length/alphabet soundness rule. Slicing `&s[a..b]` MUST prove `0 <= a <= b <= len(s)` and UTF-8 char-boundary safety. |
| `&[u8]`, `Vec<u8>`, `[T; N]`, `&[T]` | Indexed sequence with `len(x)` and `load(x, i)` | Indexing `x[i]` MUST emit `0 <= i < len(x)` proof obligation. |
| `Option<T>` | Scalarized `(is_some: Bool, value: Sort(T))` or SMT datatype | Contracts support `x is Some`, `x is None`, `x == None`, `x == Some(v)`, and guarded `unwrap(x)` / `unwrap_or(x, d)`. |
| `Result<T, E>` | Scalarized `(is_ok: Bool, ok: Sort(T), err: Sort(E))` or SMT datatype | Contracts support `x is Ok`, `x is Err`, `x == Ok(v)`, `x == Err(e)`, and guarded `unwrap(x)` / `unwrap_err(x)`. |
| Payload `enum` / `struct` / tuple struct / tuple `(A, B)` | Algebraic datatype or scalarized fields | Supports named fields (`order.subtotal`), tuple/newtype fields (`cents.0`, `pair.0`), `match`, `if let`, `let ... else`, range patterns (`0..=10`), and `?` early-return propagation. |
| `&T`, `&mut T`, `&self`, `&mut self` | Value + post-state binding (`old(x)`) | Rust's borrow checker statically guarantees `&mut` exclusivity (aliasing freedom); `## Invariants` on `T` are assumed on entry and proved on exit for all `&mut` parameters and returned `T` values. |

### 2.1 Explicit Rust Arithmetic & Panic-Freedom Soundness Rules

When verifying Rust implementations, a conforming `verifiedmark-rust/0.4` verifier MUST uphold Rust's exact runtime semantics:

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

## 3. Rust-Specific `## Limits` Directives

Extends Core `## Limits` (`Overflow` defaults to `checked`; see Core §7.1):

```markdown
## Limits
- Overflow: checked
- Panic: forbid
- Pointer width: portable
```

| Directive | Accepted Values | Default | Semantics |
| :--- | :--- | :--- | :--- |
| `- Panic:` | `forbid`, `allow` | `forbid` | When `forbid`, proves path-sensitive absence of panics (`unwrap`, indexing, `panic!`, `unreachable!`, `assert!`, div/shift panics). |
| `- Pointer width:` | `64`, `32`, `portable` | `64` | Governs `usize`/`isize` bounds; `portable` proves obligations under both 32-bit and 64-bit word sizes. |

Limits obey **Monotonic Narrowing** (Core §1): children MAY tighten (`allow -> forbid`, `64 -> portable`) and MUST NOT weaken.

---

## 4. Capability Confinement Contract

### 4.1 Rust-Specific Capability Tokens

Extends Core capabilities (Core §4.2) with:

| Capability | Meaning |
| :--- | :--- |
| `unsafe` | Permits `unsafe` blocks, `unsafe fn`, `unsafe impl`, raw pointer dereferences, and FFI (`extern`). **Forbidden by default** in all verified modules regardless of other capabilities. |
| `env` | Process environment variables, CLI arguments, and working directory (`std::env::*`). |
| `process` | Rust profile alias for Core `proc` (`std::process::*` subprocess spawning and process termination); new specs SHOULD prefer Core `proc`. |
| `threads` | OS thread spawning (`std::thread::*`). |

### 4.2 Static & Crate-Level Confinement Rules

For modules declaring `## Permissions` -> `- Only: \`pure\``, conforming Rust verifiers MUST statically forbid across verified module implementations:

1. **Zero `unsafe`:** Any `unsafe` token or `extern` FFI block (unless `unsafe` is explicitly permitted).
2. **Zero ambient `std` I/O or OS effects:** `std::fs`, `std::net`, `std::io`, `std::env`, `std::process`, `std::time`, `std::thread`, and stdout/stderr macros (`print!`, `println!`, `eprint!`, `eprintln!`, `dbg!`).
3. **Zero ambient global mutable state:** `static mut`, `thread_local!`, and `static` items containing interior mutability (`Atomic*`, `Mutex`, `RwLock`, `OnceLock`, `LazyLock`, `RefCell`, `Cell`).
4. **Zero ambient `RandomState` hashing:** `std::collections::HashMap` and `std::collections::HashSet` with default randomized hashers (`HashMap::new`, `HashMap::with_capacity`, `HashSet::new`, etc.) implicitly draw OS entropy (`rng`) and produce non-deterministic iteration order; `pure` modules MUST use deterministic ordered collections (`BTreeMap`, `BTreeSet`) or explicitly seeded hashers.
5. **Crate-level `#![no_std]` hardening (recommended):** When a crate's `_crate.rs.v.md` declares `- Only: \`pure\`` (or `alloc`), verifiers SHOULD verify `#![no_std]` and `#![forbid(unsafe_code)]` plus audit `Cargo.toml` dependencies via `## Dependencies` ceilings (Section 4.3).

### 4.3 Crate Dependency Ceilings (`## Dependencies` in `_crate.rs.v.md`)

A crate manifest (`_crate.rs.v.md`) **MAY** declare a `## Dependencies` section audited against `Cargo.toml` and `Cargo.lock` at `stage = "dependencies"`:

```markdown
## Dependencies
- Only: `harbor-core`, `serde`
- Deny: `reqwest`, `tokio`
- Transitive: forbid
- `harbor-core`: `pure`
```

| Directive | Accepted Values | Semantics |
| :--- | :--- | :--- |
| `- Only:` | `none` or `<crate>, ...` | Closed allowlist of direct runtime dependencies (`none` forbids all non-dev dependencies). |
| `- Allow:` | `<crate>, ...` | Additive allowlist of direct runtime dependencies. |
| `- Deny:` | `<crate>, ...` | Explicitly forbidden crate names (takes precedence over allow). |
| `- Transitive:` | `forbid`, `allow` | When `forbid`, audits `Cargo.lock` and rejects transitive dependencies not permitted by the policy. |
| ``- `<crate>`: `<caps>` `` | Capability list | Per-crate capability ceiling; **MUST** stay within the enclosing crate's `## Permissions` ceiling. |

**Cargo Manifest Normalization Rules:**
- Auditing **MUST** inspect `[dependencies]` and `[target.*.dependencies]` (including dotted and inline table `package = "..."` renames, resolving the actual package name).
- Crate names **MUST** normalize `-` and `_` equivalently (matching Cargo's canonical package-name semantics).
- `[dev-dependencies]` are **excluded** from runtime dependency ceilings.

---

## 5. Rust State Machine Verification Signatures

In addition to Core §9.1 `## State Machine` / `#### State Machine` rules, `verifiedmark-rust/0.4` supports exhaustive verification across idiomatic Rust transition signatures:

- `(State, State) -> bool`
- `(State, Event) -> bool`
- `(State, Event) -> Option<State>` *(`Some(next)` = accepted, `None` = rejected)*
- `(State, Event) -> Result<State, E>` *(`Ok(next)` = accepted, `Err(_)` = rejected)*
- `(State, Event) -> State` *(with `- Rejected:` or unchanged-state convention)*
- `(&mut State, Event) -> bool` or `(&mut State, Event) -> Result<(), E>`

---

## 6. Interfaces, Traits & Native Test Generation (Extension Point 2.5)

- **`## Interface`, `## Implements`, & `## Bindings`:** Map directly onto Rust `trait` definitions, many-to-many `impl Trait for Type` conformance declarations, and single-winner default `impl` bindings, with behavioral subtyping verified via SMT contract overlay:
  1. **Type-Qualified Binding Targets:** In `## Bindings`, the right-hand side **MAY** use `module::ConcreteType` (for example, ``- `discount_policy` = `policies::PercentDiscount` ``) when a module contains multiple `impl Trait for Type` blocks; ambiguous bare module targets **MUST** fail closed.
  2. **Method-Name Qualification:** `## Interface` headings **MAY** qualify method names as `Trait::method(...)` to disambiguate when a concrete type implements multiple traits sharing a method name.
  3. **Unused Parameter `_` Prefix:** A Rust `impl` parameter named `_name` (or `_`) **MAY** match spec parameter `name` for signature parity, provided parameter names are not swapped and the implementation body does not reference an unbound `_name` identifier.
- **Native `cargo test` Integration & Modeled Scenario Faults:** Conforming toolchains SHOULD generate deterministic Rust `#[test]` functions from inline GFM example tables, `#### Case`, `#### Fuzz`, `#### State Machine`, and `#### Scenario` blocks (using trait-injected virtual host capabilities for stateful services) alongside canonical `verifiedmark-report/0.4` JSON reports. Inside `#### Scenario:`, `fails with "<fault>"` settles modeled string-payload panics (`panic!("<fault>")`) so subsequent host assertions and `When` steps can continue, while `Result::Err` remains a typed return value and non-string panics, unresolved virtual-host effects, violated preconditions, and inconclusive proofs **MUST NOT** satisfy `fails with`.
