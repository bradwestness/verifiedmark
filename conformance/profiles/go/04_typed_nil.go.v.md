# readings

## Permissions
- Only: `pure`

## Behavior

### `Read(value: i64) -> (i64, error)`

- Returns `result == value`
- Returns `(err != nil) == (value == 0)`

| value | returns | error |
| --- | --- | --- |
| 0 | 0 | non_nil |
| 9 | 9 | nil |
