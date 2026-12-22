# Soundness/LetBufferAlias

Binding an owned buffer with `let` must move or borrow-track it rather than creating an unguarded second mutable alias.

## Permissions
- Only: `alloc`

## Limits
- Overflow: checked

## Behavior

### `alias_overwrite() -> int`

- Returns `result == 1`
