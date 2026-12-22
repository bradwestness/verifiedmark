# Soundness/SignedRemNegative

Hardware `rem` truncates toward zero, so negative `h` yields a negative index even with positive `len(table)`.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Behavior

### `bucket_index(h: int, size: int) -> int`

- Given `size == 1024`
- Returns `0 <= result < 1024`
