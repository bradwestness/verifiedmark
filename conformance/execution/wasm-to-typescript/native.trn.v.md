# native

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Behavior

### `inc(value: i64) -> i64`
- Given `value < 9223372036854775807`
- Returns `result == value + 1`

| value | returns |
| --- | --- |
| 9007199254740993 | 9007199254740994 |
