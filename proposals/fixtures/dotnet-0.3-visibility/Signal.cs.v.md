# Signal

## Permissions

- Only: `pure`

## State Machine

- Verify: `CanAdvance`

```mermaid
stateDiagram-v2
    [*] --> Green
    Green --> Yellow
    Yellow --> Red
    Red --> Green
```

## Behavior

### `Ready() -> bool`

- Returns `result == true`
