# conformance/source_literals

## Permissions

- Only: `pure`

## Behavior

### `limit() -> int`

- Returns `result == 10`

### `remaining(units: int = 2) -> int`

- Returns `result == 10 - units`

| units | returns |
| --- | --- |
| | 8 |
| 10 | 0 |
