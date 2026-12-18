# go/value

## Permissions
- Only: `alloc`

## Behavior

### `Value(number: int) -> (i64, error)`

- Returns `result == number`
- Returns `(err == nil) == (number >= 0)`

| number | returns | error |
| --- | --- | --- |
| 0 | 0 | nil |
| -1 | -1 | non_nil |
