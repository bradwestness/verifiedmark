# go/record_invariant

## Permissions
- Only: `pure`

## Invariants
- `Counter`: `Count >= 0`

## Behavior

### `Counter::Clear(c: mut Counter) -> unit`

- Returns `c.Count <= old(c.Count)`
