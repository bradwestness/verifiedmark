# Soundness/VacuousBoolContract

A tautological contract allows a constant-`true` stub to pass and must fail at `vacuity`.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked

## Behavior

### `check_sig(sig: int) -> bool`

- Returns `result == true or result == false`
