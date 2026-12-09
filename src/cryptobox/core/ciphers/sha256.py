"""Empreintes SHA-256 (bibliothèque standard hashlib)."""
from __future__ import annotations

import hashlib
from itertools import product

from ..alphabet import ALPHABET
from ..errors import CryptoBoxError, InvalidMessageError
from ..models import CipherResult, Step
from .base import Cipher

CHUNK = 65536


def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def find_password(target: str, length: int = 4) -> tuple[str, int]:
    target = target.strip().lower()
    if len(target) != 64 or any(c not in "0123456789abcdef" for c in target):
        raise InvalidMessageError("Une empreinte SHA-256 fait 64 caractères hexadécimaux (0–9, a–f).")
    tries = 0
    for letters in product(ALPHABET, repeat=length):
        tries += 1
        word = "".join(letters)
        if hash_text(word) == target:
            return word, tries
    raise CryptoBoxError(f"Aucun mot de {length} lettres (AAAA → ZZZZ) n'a cette empreinte.")


class Sha256Cipher(Cipher):
    slug = "sha256"
    name = "Empreintes SHA-256"
    description = ("Une empreinte de 64 caractères hexadécimaux : le moindre changement du texte "
                   "ou du fichier la rend totalement différente.")
    key_label = ""
    key_hint = ""

    def validate_key(self, key) -> None:
        return None

    def encrypt(self, message: str, key=None) -> CipherResult:
        digest = hash_text(message)
        return CipherResult(digest, (
            Step("Texte", f"« {message} » ({len(message.encode('utf-8'))} octets en UTF-8)"),
            Step("hashlib.sha256(texte).hexdigest()", digest),
        ))

    def decrypt(self, message: str, key=None) -> CipherResult:
        word, tries = find_password(message)
        return CipherResult(word, (
            Step("Force brute", f"Essai de AAAA, AAAB… : trouvé après {tries} essais sur {26 ** 4}."),
            Step("Vérification", f"SHA-256({word}) = {hash_text(word)}"),
        ))
