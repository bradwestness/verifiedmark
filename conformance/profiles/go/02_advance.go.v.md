# go/advance

## Permissions
- Only: `pure`

## Invariants
- `Counter`: `0 <= Count <= 100`

## Behavior

### `Counter::Advance(c: mut Counter) -> unit`

- Returns `c.Count >= old(c.Count)`
- When `c.Count < 100`, returns `c.Count == old(c.Count) + 1`

| c |
| --- |
| Counter { Count: 42 } |
| Counter { Count: 100 } |
