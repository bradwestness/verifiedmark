# conformance/decode_bytes

## Permissions

- Only: `pure`

## Behavior

### `unsigned_big(payload: bytes) -> int`

- Given `len(payload) == 2`
- Returns `result == 256 * load_u8(payload, 0) + load_u8(payload, 1)`

| payload | returns |
| --- | --- |
| b"\x01\x02" | 258 |
| b"\xff\xff" | 65535 |

### `signed_little(payload: bytes) -> int`

- Given `len(payload) == 2`
- When `load_u8(payload, 1) < 128`, returns `result == load_u8(payload, 0) + 256 * load_u8(payload, 1)`
- When `load_u8(payload, 1) >= 128`, returns `result == load_u8(payload, 0) + 256 * (load_u8(payload, 1) - 256)`

| payload | returns |
| --- | --- |
| b"\x00\x80" | -32768 |
| b"\xff\x7f" | 32767 |
| b"\xff\xff" | -1 |

### `empty(payload: bytes) -> int`

- Given `len(payload) == 0`
- Returns `result == 0`

| payload | returns |
| --- | --- |
| b"" | 0 |
