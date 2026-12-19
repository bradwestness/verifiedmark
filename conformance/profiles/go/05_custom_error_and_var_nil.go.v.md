# customerr

## Permissions
- Only: `alloc`

## Behavior

### `CheckLimit(value: i64) -> (i64, error)`

- Returns `result == value`
- Returns `(err != nil) == (value <= 0)`

| value | returns | error |
| --- | --- | --- |
| -1 | -1 | non_nil |
| 0 | 0 | non_nil |
| 5 | 5 | nil |
