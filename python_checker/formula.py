from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class Kind(Enum):
    TRUE = auto()
    FALSE = auto()
    ATOM = auto()

    NOT = auto()
    AND = auto()
    OR = auto()
    IMPLIES = auto()

    EX = auto()
    AX = auto()
    EF = auto()
    AF = auto()
    EG = auto()
    AG = auto()
    EU = auto()
    AU = auto()


@dataclass
class Formula:
    kind: Kind
    atom: str | None = None
    left: "Formula | None" = None
    right: "Formula | None" = None
