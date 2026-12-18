from dataclasses import dataclass

__class__ = 10


@dataclass(frozen=True)
class Reading:
    def number(self) -> int:
        return __class__


def value() -> int:
    return Reading().number()
