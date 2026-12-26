"""Registre des chiffrements disponibles (la sidebar et le dashboard s'y appuient)."""
from __future__ import annotations

from .ciphers.base import Cipher
from .ciphers.caesar import CaesarCipher
from .ciphers.fingerprint import FingerprintCipher
from .ciphers.rsa import RsaCipher
from .ciphers.sha256 import Sha256Cipher
from .ciphers.substitution import SubstitutionCipher
from .ciphers.transposition import TranspositionCipher
from .ciphers.vigenere import VigenereCipher


class Registry:
    def __init__(self) -> None:
        self._ciphers: dict[str, Cipher] = {}

    def register(self, cipher: Cipher) -> Cipher:
        if cipher.slug in self._ciphers:
            raise ValueError(f"Chiffrement déjà enregistré : {cipher.slug}")
        self._ciphers[cipher.slug] = cipher
        return cipher

    def get(self, slug: str) -> Cipher:
        return self._ciphers[slug]

    def all(self) -> list[Cipher]:
        return list(self._ciphers.values())


def default_registry() -> Registry:
    registry = Registry()
    for cipher in (CaesarCipher(), SubstitutionCipher(), TranspositionCipher(), VigenereCipher(),
                   RsaCipher(), Sha256Cipher(), FingerprintCipher()):
        registry.register(cipher)
    return registry
