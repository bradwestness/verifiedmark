# conformance/retry

## Permissions

- Only: `pure`

## Behavior

### `retry(status: int | None) -> bool`

- When `status is None`, returns `result == true`
- When `status is not None`, returns `result == (unwrap(status) >= 500)`

| status | returns |
| --- | --- |
| None | true |
| 499 | false |
| 500 | true |
