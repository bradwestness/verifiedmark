from typing import Annotated


def within_limit(value: Annotated[int, "i64"]) -> bool:
    return value <= 7
