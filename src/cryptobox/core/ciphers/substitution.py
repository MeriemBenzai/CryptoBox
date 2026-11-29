"""Substitution monoalphabétique : A -> 1re lettre de la clé, B -> 2e, etc."""
from __future__ import annotations

import random

from ..alphabet import ALPHABET
from ..models import CipherResult, Step
from ..validation import validate_message, validate_substitution_key
from .base import Cipher

PREVIEW = 12


def random_key() -> str:
    """Génère une clé valide aléatoire (permutation de l'alphabet)."""
    letters = list(ALPHABET)
    random.shuffle(letters)
    return "".join(letters)


class SubstitutionCipher(Cipher):
    slug = "substitution"
    name = "Substitution"
    description = "Chaque lettre est remplacée par sa correspondante dans une clé de 26 lettres distinctes."
    key_label = "Clé (26 lettres)"
    key_hint = "A devient la 1re lettre de la clé, B la 2e, etc."

    def validate_key(self, key):
        return validate_substitution_key(key)

    def encrypt(self, message: str, key) -> CipherResult:
        return self._apply(message, key, encrypt=True)

    def decrypt(self, message: str, key) -> CipherResult:
        return self._apply(message, key, encrypt=False)

    def _apply(self, message: str, key, encrypt: bool) -> CipherResult:
        validate_message(message)
        key = self.validate_key(key)
        src, dst = (ALPHABET, key) if encrypt else (key, ALPHABET)
        table = dict(zip(src, dst))
        text = "".join(table[c] for c in message)
        seen: list[str] = []
        for c in message:
            if c not in seen:
                seen.append(c)
        pairs = "   ".join(f"{c}→{table[c]}" for c in seen[:PREVIEW])
        if len(seen) > PREVIEW:
            pairs += f"   … (+{len(seen) - PREVIEW})"
        steps = (
            Step("Table de correspondance", " ".join(src) + "\n" + " ".join(dst)),
            Step("Lettres rencontrées", pairs),
        )
        return CipherResult(text, steps, {"table": table})
