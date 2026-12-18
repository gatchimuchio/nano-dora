"""An untrusted proposal. Only verified HDS actions can produce an answer."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Evidence:
    index: int
    rule: str
    facts: tuple[str, ...]
