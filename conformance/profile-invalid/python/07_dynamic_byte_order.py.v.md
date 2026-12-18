# conformance/dynamic_byte_order

## Permissions

- Only: `pure`

## Behavior

### `value(payload: bytes, order: str) -> int`

- Given `len(payload) == 1`
- Returns `result == load_u8(payload, 0)`
