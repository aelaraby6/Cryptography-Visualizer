from dataclasses import dataclass, field
from typing import Any


@dataclass
class Step:
    title: str
    description: str
    table: list[list[Any]] | None = None
    data: dict[str, Any] = field(default_factory=dict)
    highlight: list[Any] = field(default_factory=list)
    kind: str = "text"
