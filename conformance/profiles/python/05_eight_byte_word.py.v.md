# conformance/eight_byte_word

## Permissions

- Only: `pure`

## Behavior

### `word(payload: bytes) -> int`

- Given `len(payload) == 8`
- Returns `result >= 0`

| payload | returns |
| --- | --- |
| b"\xff\xff\xff\xff\xff\xff\xff\xff" | 18446744073709551615 |
