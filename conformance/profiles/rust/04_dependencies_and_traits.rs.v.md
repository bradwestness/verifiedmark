# harbor/crate

Demonstrates `verifiedmark-rust/0.2` crate `## Dependencies` ceilings and qualified `## Bindings`.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked
- Panic: forbid
- Pointer width: portable

## Dependencies
- Only: `harbor-core`
- Deny: `reqwest`, `tokio`
- Transitive: forbid
- `harbor-core`: `pure`

## Bindings
- `discount_policy` = `policies::PercentDiscount`
