def value(payload: bytes) -> int:
    return int.from_bytes(payload, "big")
