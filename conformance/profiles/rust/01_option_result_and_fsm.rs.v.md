# cargo/manifest_rules

Sample Rust Profile (`verifiedmark-rust/0.2`) specification exercising `Option<T>`, `Result<T, E>`, panic-freedom, and `Option<State>` state machine transitions.

## Permissions
- Only: `pure`

## Limits
- Overflow: checked
- Panic: forbid

## State Machine
- Verify: `transition`

```mermaid
stateDiagram-v2
    [*] --> Berthed
    Berthed --> Loaded : Load
    Loaded --> Underway : Depart
    Underway --> Berthed : Dock
    Loaded --> Berthed : Unload
    Berthed --> [*]
```

## Behavior

### `safe_load_tonnes(current_tonnes: u64, added_tonnes: u64, max_tonnes: u64) -> Option<u64>`

Adds cargo weight if and only if the combined load does not exceed the Plimsoll limit `max_tonnes`.

- Given `current_tonnes <= max_tonnes`
- When `added_tonnes <= max_tonnes - current_tonnes`, returns `result == Some(current_tonnes + added_tonnes)`
- When `added_tonnes > max_tonnes - current_tonnes`, returns `result == None`

| current_tonnes | added_tonnes | max_tonnes | returns |
| --- | --- | --- | --- |
| 100 | 50 | 200 | Some(150) |
| 180 | 50 | 200 | None |
| 200 | 0 | 200 | Some(200) |

### `transition(current: VesselState, event: VesselEvent) -> Option<VesselState>`

Returns `Some(next)` if and only if the state diagram permits `(current, event)`.
