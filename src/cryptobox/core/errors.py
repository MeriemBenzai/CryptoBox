"""Exceptions métier. Leurs messages sont affichés tels quels dans l'interface."""
from __future__ import annotations


class CryptoBoxError(Exception):
    """Classe de base de toutes les erreurs de CryptoBox."""


class InvalidMessageError(CryptoBoxError):
    """Le message ne respecte pas la convention (lettres majuscules A-Z)."""


class InvalidKeyError(CryptoBoxError):
    """La clé est invalide pour l'algorithme choisi."""
