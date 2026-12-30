# verifiedmark_site

Pure-Terrane Slipform + Tarmac static site generator for **`verifiedmark.westness.cc`**.
Renders `index.html` and `sitemap.xml` from compile-time verified Tarmac `views/*.trn.{html,xml}`
templates (`@extends`, `@slot`, `@yield`, `@include`, `@theme`), audits internal links and
`#anchor` fragments with `ext/slipform/site_index::ssg_check_links`, emits `terrane.boot.mjs`
from `ext/browser/bridge::boot_module_js()`, copies static site assets (`styles.css`,
`robots.txt`) into the output directory, and supports `--serve [--port <N>]` zero-Node
live-reload preview via `ext/slipform/serve::slipform_serve`.

## Permissions
- Only: `alloc, async, clock, io, fs, net, rng, dom`

## Dependencies
- `std` (allow: `alloc, async, clock, io, fs, net, rng`)
- `ext/slipform` (allow: `alloc, async, clock, io, fs, net, rng`)
- `ext/browser` (allow: `alloc, dom`)

## Entrypoint
- `main`

## Limits
- Wasm size: <= 768 KB
- Memory: <= 16 MB
- Fuel: <= 200,000,000
- Overflow: checked
