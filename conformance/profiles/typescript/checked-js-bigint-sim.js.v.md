# conformance/checked-js-bigint-sim

## Permissions

- Only: `pure`

## Behavior

### `withinCap(value: i64) -> bool`

- Returns `result == (value <= 7)`

| value | returns |
| --- | --- |
| 7 | true |
| 8 | false |

#### Simulate (2 seeds, seed_start: 10)
- `withinCap(7) == true`
- `withinCap(8) == false`
