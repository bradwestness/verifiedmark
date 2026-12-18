# conformance/js-retry

## Permissions

- Only: `pure`

## Behavior

### `shouldRetry(status: number) -> bool`

- Returns `result == (status >= 500)`

| status | returns |
| ------ | ------- |
| 499    | false   |
| 500    | true    |
