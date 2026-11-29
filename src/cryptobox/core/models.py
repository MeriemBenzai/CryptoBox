"""Structures de données échangées entre le noyau et l'interface."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Step:
    """Une étape de transformation, affichable telle quelle."""
    title: str
    detail: str = ""


@dataclass(frozen=True)
class CipherResult:
    text: str
    steps: tuple[Step, ...] = ()
    # Données structurées optionnelles pour les visualisations (ex. grille).
    extra: dict[str, Any] = field(default_factory=dict)
