"""Chiffrement de César : C = (M + k) mod 26."""
from __future__ import annotations

from ..alphabet import to_index, to_letter
from ..models import CipherResult, Step
from ..validation import validate_caesar_key, validate_message
from .base import Cipher

PREVIEW = 10  # nombre de lettres détaillées dans les étapes


def shift(text: str, k: int) -> str:
    """Décale chaque lettre de k positions (k peut être négatif)."""
    return "".join(to_letter(to_index(c) + k) for c in text)


class CaesarCipher(Cipher):
    slug = "caesar"
    name = "César"
    description = "Chaque lettre est décalée de k positions dans l'alphabet : C = (M + k) mod 26."
    key_label = "Clé k"
    key_hint = "Entier de 0 à 25 (les autres valeurs sont ramenées modulo 26)."

    def validate_key(self, key):
        return validate_caesar_key(key)

    def encrypt(self, message: str, key) -> CipherResult:
        validate_message(message)
        k = self.validate_key(key)
        text = shift(message, k)
        return CipherResult(text, self._steps(message, text, k, encrypt=True))

    def decrypt(self, message: str, key) -> CipherResult:
        validate_message(message)
        k = self.validate_key(key)
        text = shift(message, -k)
        return CipherResult(text, self._steps(message, text, k, encrypt=False))

    @staticmethod
    def _steps(source: str, result: str, k: int, encrypt: bool) -> tuple[Step, ...]:
        sign = "+" if encrypt else "−"
        formula = f"C = (M + {k}) mod 26" if encrypt else f"M = (C − {k}) mod 26"
        lines = [
            f"{s} ({to_index(s):>2}) {sign} {k} → {to_index(d):>2} ({d})"
            for s, d in list(zip(source, result))[:PREVIEW]
        ]
        if len(source) > PREVIEW:
            lines.append(f"… et {len(source) - PREVIEW} autres lettres")
        return (
            Step("Formule appliquée", formula),
            Step("Décalage lettre par lettre", "\n".join(lines)),
        )
