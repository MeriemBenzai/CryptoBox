"""Chiffrement de Vigenère : C = (M + K) mod 26, la clé avançant lettre après lettre.

Conventions du TP 2 :
- tout est mis en majuscules et les accents sont retirés (« Clé à l'école » → « CLE A L'ECOLE ») ;
- espaces, chiffres et ponctuation sont recopiés tels quels ;
- la clé n'avance que sur les lettres (un espace ou une virgule ne consomme pas de lettre de clé).
"""
from __future__ import annotations

import unicodedata

from ..alphabet import ALPHABET, to_index, to_letter
from ..errors import InvalidKeyError, InvalidMessageError
from ..models import CipherResult, Step
from .base import Cipher

PREVIEW = 12  # nombre de lettres détaillées dans les étapes

_LIGATURES = {"Œ": "OE", "Æ": "AE", "ß": "SS"}


def normalize(text: str) -> str:
    """Majuscules, accents retirés, tout le reste (espaces, chiffres, ponctuation) conservé."""
    upper = "".join(_LIGATURES.get(c, c) for c in text.upper())
    decomposed = unicodedata.normalize("NFD", upper)
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")


def letters_only(text: str) -> str:
    """Ne garde que les lettres A–Z (après normalisation)."""
    return "".join(c for c in normalize(text) if c in ALPHABET)


def validate_vigenere_key(key: str) -> str:
    """Retourne la clé normalisée (lettres A–Z uniquement)."""
    raw = normalize(str(key or "")).strip()
    if not raw:
        raise InvalidKeyError("La clé est vide : entrez un mot-clé (ex. CLE).")
    bad = next((c for c in raw if c not in ALPHABET), None)
    if bad is not None:
        raise InvalidKeyError(f"Clé invalide : « {bad} » n'est pas une lettre (A–Z uniquement).")
    return raw


def vigenere(text: str, key: str, direction: int) -> str:
    """Applique Vigenère ; direction = +1 pour chiffrer, −1 pour déchiffrer.

    L'indice de clé `j` n'avance que lorsqu'on traite une lettre.
    """
    out = []
    j = 0
    for c in normalize(text):
        if c in ALPHABET:
            k = to_index(key[j % len(key)])
            out.append(to_letter(to_index(c) + direction * k))
            j += 1
        else:
            out.append(c)
    return "".join(out)


class VigenereCipher(Cipher):
    slug = "vigenere"
    name = "Vigenère"
    description = ("Un César dont le décalage change à chaque lettre en suivant un mot-clé : "
                   "C = (M + K) mod 26. Espaces, chiffres et ponctuation sont recopiés.")
    key_label = "Mot-clé"
    key_hint = "Lettres A–Z (A = 0, B = 1 … Z = 25). La clé n'avance que sur les lettres."

    def validate_key(self, key) -> str:
        return validate_vigenere_key(key)

    def encrypt(self, message: str, key) -> CipherResult:
        return self._run(message, key, +1)

    def decrypt(self, message: str, key) -> CipherResult:
        return self._run(message, key, -1)

    def _run(self, message: str, key, direction: int) -> CipherResult:
        k = self.validate_key(key)
        source = normalize(message)
        if not any(c in ALPHABET for c in source):
            raise InvalidMessageError("Le message ne contient aucune lettre à traiter.")
        text = vigenere(source, k, direction)
        return CipherResult(text, self._steps(source, text, k, direction))

    @staticmethod
    def _steps(source: str, result: str, key: str, direction: int) -> tuple[Step, ...]:
        sign = "+" if direction > 0 else "−"
        formula = "C = (M + K) mod 26" if direction > 0 else "M = (C − K) mod 26"
        lines, j = [], 0
        for s, d in zip(source, result):
            if s not in ALPHABET:
                continue
            if j < PREVIEW:
                k = key[j % len(key)]
                lines.append(f"{s} ({to_index(s):>2}) {sign} {k} ({to_index(k):>2}) → {to_index(d):>2} ({d})")
            j += 1
        if j > PREVIEW:
            lines.append(f"… et {j - PREVIEW} autres lettres")
        return (
            Step("Convention", "Majuscules, accents retirés ; les autres caractères sont recopiés "
                               "et ne consomment pas de lettre de clé."),
            Step("Formule appliquée", f"{formula}   —   clé {key} = "
                                      + " ".join(str(to_index(c)) for c in key)),
            Step("Lettre par lettre", "\n".join(lines)),
        )
