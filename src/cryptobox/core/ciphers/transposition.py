"""Transposition par colonnes.

Convention : le message est écrit en lignes sous le mot-clé (dernière ligne
complétée par des X). Les colonnes sont numérotées dans l'ordre alphabétique
des lettres du mot-clé (à lettres égales, la plus à gauche passe d'abord),
puis lues de haut en bas dans cet ordre.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..alphabet import group_letters
from ..errors import InvalidMessageError
from ..models import CipherResult, Step
from ..validation import validate_keyword, validate_message
from .base import Cipher

PAD = "X"


def column_order(keyword: str) -> tuple[int, ...]:
    """Indices des colonnes dans l'ordre de lecture (tri stable sur la lettre)."""
    return tuple(sorted(range(len(keyword)), key=lambda i: (keyword[i], i)))


def column_ranks(keyword: str) -> tuple[int, ...]:
    """Rang (1..n) de chaque colonne dans l'ordre alphabétique."""
    ranks = [0] * len(keyword)
    for rank, col in enumerate(column_order(keyword), start=1):
        ranks[col] = rank
    return tuple(ranks)


@dataclass(frozen=True)
class TranspositionLayout:
    """Grille complète, pour l'affichage et l'animation."""
    keyword: str
    rows: tuple[str, ...]
    ranks: tuple[int, ...]
    column_order: tuple[int, ...]
    padding: int  # nombre de X ajoutés (connu seulement au chiffrement)

    @property
    def n_cols(self) -> int:
        return len(self.keyword)

    @property
    def n_rows(self) -> int:
        return len(self.rows)


def _grid_text(rows) -> str:
    return "\n".join(" ".join(r) for r in rows)


class TranspositionCipher(Cipher):
    slug = "transposition"
    name = "Transposition"
    description = "Le message est écrit en lignes sous un mot-clé, puis lu colonne par colonne dans l'ordre alphabétique."
    key_label = "Mot-clé"
    key_hint = "Lettres majuscules ; les lettres répétées sont départagées de gauche à droite."

    def validate_key(self, key):
        return validate_keyword(key)

    def encrypt(self, message: str, key) -> CipherResult:
        validate_message(message)
        keyword = self.validate_key(key)
        n = len(keyword)
        padding = -len(message) % n
        padded = message + PAD * padding
        rows = tuple(padded[i:i + n] for i in range(0, len(padded), n))
        order = column_order(keyword)
        text = "".join(row[c] for c in order for row in rows)
        layout = TranspositionLayout(keyword, rows, column_ranks(keyword), order, padding)

        pad_note = f" · {padding} « X » ajouté(s)" if padding else ""
        reads = "\n".join(
            f"n°{rank} · colonne {keyword[c]} : {''.join(row[c] for row in rows)}"
            for rank, c in enumerate(order, start=1)
        )
        steps = (
            Step("Écriture en lignes", f"{n} colonnes · {len(rows)} lignes{pad_note}\n{_grid_text(rows)}"),
            self._rank_step(keyword, layout.ranks),
            Step("Lecture des colonnes (de haut en bas)", reads + f"\n→ {group_letters(text)}"),
        )
        return CipherResult(text, steps, {"layout": layout})

    def decrypt(self, message: str, key) -> CipherResult:
        validate_message(message)
        keyword = self.validate_key(key)
        n = len(keyword)
        if len(message) % n:
            raise InvalidMessageError(
                f"Le message chiffré fait {len(message)} lettres : ce n'est pas un multiple "
                f"de {n} (longueur du mot-clé)."
            )
        n_rows = len(message) // n
        order = column_order(keyword)
        columns: dict[int, str] = {}
        for pos, col in enumerate(order):
            columns[col] = message[pos * n_rows:(pos + 1) * n_rows]
        rows = tuple("".join(columns[c][r] for c in range(n)) for r in range(n_rows))
        text = "".join(rows)
        layout = TranspositionLayout(keyword, rows, column_ranks(keyword), order, 0)

        cuts = "\n".join(
            f"n°{rank} · colonne {keyword[c]} ← {columns[c]}"
            for rank, c in enumerate(order, start=1)
        )
        steps = (
            self._rank_step(keyword, layout.ranks),
            Step("Découpage en colonnes", f"{n_rows} lettres par colonne\n{cuts}"),
            Step(
                "Lecture en lignes",
                f"{_grid_text(rows)}\n→ {group_letters(text)}\n"
                "(les X en fin de texte peuvent être du remplissage)",
            ),
        )
        return CipherResult(text, steps, {"layout": layout})

    @staticmethod
    def _rank_step(keyword: str, ranks) -> Step:
        note = ""
        if len(set(keyword)) < len(keyword):
            note = "\nLettres répétées : la plus à gauche est numérotée en premier."
        return Step(
            "Ordre alphabétique des colonnes",
            " ".join(keyword) + "\n" + " ".join(str(r) for r in ranks) + note,
        )
