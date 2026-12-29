# verifiedmark_site_client

Pure-Terrane, Z3-verified browser WebAssembly controller (`Only: alloc, dom`) powering the
reading-theme toggle (`#theme-toggle` with `matchMedia` and `vm-theme` `localStorage` persistence)
on **`verifiedmark.westness.cc`** via `terrane.boot.mjs` with zero hand-written JavaScript.

## Permissions
- Only: `alloc, dom`

## Dependencies
- `std/core` (allow: `pure`)
- `ext/browser` (allow: `alloc, dom`)

## Entrypoint
- `main::mount`

## Limits
- Wasm size: <= 64 KB
- Memory: <= 2 MB
- Fuel: <= 2,000,000
- Overflow: checked
