# ledger/ring_buffer

Sample Rust Profile (`verifiedmark-rust/0.2`) specification exercising `&mut` receivers, `## Invariants`, `old(...)`, and `Result<T, E>` return types.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked
- Panic: forbid

## Invariants
- `RingCounter`: `0 <= count <= cap and cap > 0`

## Behavior

### `RingCounter::try_push(&mut self) -> Result<usize, BufferError>`

Increments the occupancy counter up to `cap`, returning the new occupancy or `Err(BufferError::Full)`.

- When `old(self.count) < self.cap`, returns `result == Ok(old(self.count) + 1) and self.count == old(self.count) + 1`
- When `old(self.count) == self.cap`, returns `result == Err(BufferError::Full) and self.count == old(self.count)`
