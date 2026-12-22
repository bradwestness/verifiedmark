# Soundness/ShiftWidthOverflow

Shift counts `>= 64` wrap modulo 64 on WebAssembly `i64.shl` and must be rejected under checked arithmetic.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Behavior

### `bad_shift() -> int`

- Returns `result == 0`
