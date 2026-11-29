"""Validation des messages et des clés, partagée par tous les chiffrements."""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass

from .alphabet import ALPHABET, SIZE
from .errors import InvalidKeyError, InvalidMessageError


def clean_text(text: str) -> str:
    """Met en majuscules, retire accents, espaces et ponctuation (aide à la saisie)."""
    decomposed = unicodedata.normalize("NFD", text.upper())
    return "".join(c for c in decomposed if c in ALPHABET)


def find_invalid_char(text: str) -> tuple[int, str] | None:
    """Premier caractère hors A-Z : (position à partir de 0, caractère)."""
    for pos, ch in enumerate(text):
        if ch not in ALPHABET:
            return pos, ch
    return None


_NAMED_CHARS = {" ": "espace", "\n": "retour à la ligne", "\t": "tabulation"}


def _describe(ch: str) -> str:
    return _NAMED_CHARS.get(ch, f"« {ch} »")


def validate_message(message: str) -> str:
    if not message:
        raise InvalidMessageError("Le message est vide.")
    bad = find_invalid_char(message)
    if bad:
        pos, ch = bad
        raise InvalidMessageError(
            f"Caractère invalide ({_describe(ch)}) en position {pos + 1} : "
            "seules les lettres majuscules A–Z sont acceptées (ni espace, ni accent)."
        )
    return message


def validate_caesar_key(key: int | str) -> int:
    """Retourne k ramené dans [0, 25]."""
    if isinstance(key, bool):
        raise InvalidKeyError("La clé k doit être un nombre entier.")
    if isinstance(key, int):
        return key % SIZE
    text = str(key).strip()
    if not text:
        raise InvalidKeyError("La clé k est vide : entrez un nombre entier.")
    try:
        return int(text) % SIZE
    except ValueError:
        raise InvalidKeyError(f"La clé « {text} » n'est pas un nombre entier.") from None


@dataclass(frozen=True)
class KeyDiagnosis:
    """État détaillé d'une clé de substitution (utile pour la validation en direct)."""
    length: int
    invalid: tuple[str, ...]
    duplicates: tuple[str, ...]
    missing: tuple[str, ...]

    @property
    def is_valid(self) -> bool:
        return self.length == SIZE and not (self.invalid or self.duplicates or self.missing)

    def message(self) -> str:
        if self.is_valid:
            return "Clé valide : 26 lettres distinctes."
        parts = [f"{self.length}/26 lettres"]
        if self.invalid:
            parts.append("caractères interdits : " + ", ".join(self.invalid))
        if self.duplicates:
            parts.append("en double : " + ", ".join(self.duplicates))
        if self.missing and len(self.missing) <= 12:
            parts.append("manquantes : " + ", ".join(self.missing))
        return " · ".join(parts)


def diagnose_substitution_key(key: str) -> KeyDiagnosis:
    invalid: list[str] = []
    for ch in key:
        if ch not in ALPHABET and ch not in invalid:
            invalid.append(ch)
    letters = [c for c in key if c in ALPHABET]
    duplicates = tuple(c for c in ALPHABET if letters.count(c) > 1)
    missing = tuple(c for c in ALPHABET if c not in letters)
    return KeyDiagnosis(len(key), tuple(invalid), duplicates, missing)


def validate_substitution_key(key: str) -> str:
    diagnosis = diagnose_substitution_key(key)
    if not diagnosis.is_valid:
        raise InvalidKeyError("Clé de substitution invalide — " + diagnosis.message())
    return key


def validate_keyword(keyword: str) -> str:
    if not keyword:
        raise InvalidKeyError("Le mot-clé est vide.")
    bad = find_invalid_char(keyword)
    if bad:
        pos, ch = bad
        raise InvalidKeyError(
            f"Mot-clé invalide : caractère {_describe(ch)} en position {pos + 1} "
            "(lettres majuscules A–Z uniquement)."
        )
    return keyword
