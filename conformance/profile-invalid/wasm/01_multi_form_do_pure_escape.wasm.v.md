# Soundness/DoPureEscape

Multi-form `(do ...)` must check every child for capabilities; a pure module must not execute `fs.write_bytes`.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Behavior

### `run() -> int`

- Returns `result == 0`
