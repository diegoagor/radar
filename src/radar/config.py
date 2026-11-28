"""Load the watchlist configuration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

DEFAULT_WATCHLIST = Path("config/watchlist.yaml")


@dataclass(frozen=True)
class Entity:
    name: str
    category: str
    query: str
    lang: str = "es"
    country: str = "ES"


def load_watchlist(path: Path | str = DEFAULT_WATCHLIST) -> list[Entity]:
    """Read the YAML watchlist and return a list of entities.

    Fails loudly on duplicated names or missing fields: a silent config error
    here would mean silently missing news later.
    """
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    entities = [Entity(**item) for item in raw.get("entities", [])]

    names = [e.name for e in entities]
    duplicated = {n for n in names if names.count(n) > 1}
    if duplicated:
        raise ValueError(f"Duplicated entity names in watchlist: {sorted(duplicated)}")
    return entities
