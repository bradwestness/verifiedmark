def unsigned_big(payload: bytes) -> int:
    return int.from_bytes(payload, "big")


def signed_little(payload: bytes) -> int:
    return int.from_bytes(bytes=payload, byteorder="little", signed=True)


def empty(payload: bytes) -> int:
    return int.from_bytes(payload, "big", signed=True)
