# Soundness/UnguardedRecursion

Direct recursion without a verified termination measure must fail closed rather than proving a contradiction.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Behavior

### `spin(x: int) -> int`

- Given `0 <= x <= 100`
- Returns `result == x + 1 and result == x + 2`
