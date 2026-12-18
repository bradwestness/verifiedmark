# go/byte_length

## Permissions
- Only: `pure`

## Behavior

### `ByteLength(text: string) -> i64`

- Returns `result == len(text)`

| text | returns |
| --- | --- |
| "" | 0 |
| "é" | 2 |
