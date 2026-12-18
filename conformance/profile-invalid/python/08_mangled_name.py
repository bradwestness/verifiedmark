from dataclasses import dataclass

__LIMIT = 10
_Reading__LIMIT = 20


@dataclass(frozen=True)
class Reading:
    def number(self) -> int:
        return __LIMIT


def value() -> int:
    return Reading().number()
