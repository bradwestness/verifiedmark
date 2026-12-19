# conformance/bigint-sim-fail

## Permissions

- Only: `pure`

## Behavior

### `withinCap(value: i64) -> bool`

- Returns `result == (value <= 7)`

| value | returns |
| --- | --- |
| 7 | true |

#### Simulate (2 seeds, seed_start: 10)
- `withinCap(7) == false`
