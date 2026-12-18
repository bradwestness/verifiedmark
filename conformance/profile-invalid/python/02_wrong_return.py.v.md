# refunds/refund_limit

A merchant can supply a refund limit override. An absent override uses the
shop's default limit.

## Permissions

- Only: `pure`

## Behavior

### `refund_limit(default_limit_cents: int, *, override_cents: int | None = None) -> int`


- When `override_cents is None`, returns `result == default_limit_cents`
- When `override_cents is not None`, returns `result == override_cents`

| default_limit_cents | override_cents | returns |
| -------------- | -------------- | ------- |
| 1000           |                | 1000    |
| 1000           | None           | 1000    |
| 1000           | 500            | 500     |
| 1000           | 2000           | 2000    |
| 1000           | 0              | 0       |
