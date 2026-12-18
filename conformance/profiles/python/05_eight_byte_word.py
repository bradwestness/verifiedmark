def word(payload: bytes) -> int:
    return int.from_bytes(payload, "little", signed=False)
