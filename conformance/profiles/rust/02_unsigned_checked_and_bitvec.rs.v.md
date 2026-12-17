# framing/bit_flags

Sample Rust Profile (`verifiedmark-rust/0.2`) specification exercising fixed-width unsigned integers (`u8`, `u32`), `## Constants`, `Overflow: bv`, and `Pointer width: portable`.

## Permissions
- Only: `pure`

## Constants
- `LOW_NIBBLE = 0x0F`
- `MAX_SHIFT = 7`

## Limits
- Overflow: bv
- Panic: forbid
- Pointer width: portable

## Behavior

### `mask_low_nibble(flags: u8) -> u8`

Returns the lower four bits of an 8-bit flag byte.

- Returns `result == (flags & LOW_NIBBLE)`
- Returns `result <= 15`

| flags | returns |
| --- | --- |
| 0x00 | 0x00 |
| 0xAB | 0x0B |
| 0xFF | 0x0F |

### `shift_left_bounded(value: u32, shift: u32) -> u32`

Shifts a 32-bit unsigned word left by a bounded shift count (`0..=MAX_SHIFT`).

- Given `shift <= MAX_SHIFT`
- Returns `result == (value << shift)`

| value | shift | returns |
| --- | --- | --- |
| 1 | 0 | 1 |
| 1 | 4 | 16 |
| 3 | 7 | 384 |
