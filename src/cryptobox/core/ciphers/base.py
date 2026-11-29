"""Interface commune des chiffrements.

Ajouter un algorithme = créer un fichier qui hérite de `Cipher`, puis
l'enregistrer dans `core/registry.py`.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..models import CipherResult


class Cipher(ABC):
    slug: str           # identifiant technique unique
    name: str           # nom affiché
    description: str    # phrase de présentation
    key_label: str      # libellé du champ clé
    key_hint: str       # aide sous le champ clé

    @abstractmethod
    def validate_key(self, key: Any) -> Any:
        """Retourne la clé normalisée ou lève InvalidKeyError."""

    @abstractmethod
    def encrypt(self, message: str, key: Any) -> CipherResult: ...

    @abstractmethod
    def decrypt(self, message: str, key: Any) -> CipherResult: ...
