# receiver

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Imports
- `native.wasm.v.md`

## Behavior

### `next(value: i64) -> i64`
- Given `value < 9223372036854775807`
- Returns `result == value + 1`

| value | returns |
| --- | --- |
| 9007199254740993 | 9007199254740994 |
