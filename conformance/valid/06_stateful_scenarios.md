# Orders/Service

Stateful order payment service exercising Core Level 2 `#### Scenario:` fixtures.

## Permissions
- Only: `alloc, db, http`

## Behavior

### `pay_order(id: bytes) -> bytes`

Marks an unpaid order as paid after charging the payment gateway.

- Given `len(id) <= 64`
- Returns `len(result) >= 2`

#### Scenario: paying an existing unpaid order marks it paid
- Given `db["order:ord1"] = "{\"id\":\"ord1\",\"cents\":2500,\"paid\":false}"`
- Given `http POST "https://pay.test/charge" -> 200 "{\"ok\":true}"`
- When `pay_order("ord1")`
- Then `returns contains "\"paid\":true"`
- Then `db["order:ord1"] == "{\"id\":\"ord1\",\"cents\":2500,\"paid\":true}"`
