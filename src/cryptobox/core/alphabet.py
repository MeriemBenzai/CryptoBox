"""Constantes et conversions lettre <-> indice (A=0 ... Z=25)."""
from __future__ import annotations

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SIZE = len(ALPHABET)


def to_index(letter: str) -> int:
    return ord(letter) - ord("A")


def to_letter(index: int) -> str:
    return chr(ord("A") + index % SIZE)


def group_letters(text: str, size: int = 5) -> str:
    """'ABCDEFGH' -> 'ABCDE FGH' (affichage uniquement)."""
    return " ".join(text[i:i + size] for i in range(0, len(text), size))
