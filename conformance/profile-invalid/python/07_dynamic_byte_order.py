def value(payload: bytes, order: str) -> int:
    return int.from_bytes(payload, order)
