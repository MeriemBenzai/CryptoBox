"""Association slug du chiffrement -> (classe de page, icône de sidebar).

Pour ajouter un outil : créer son chiffrement dans core/, sa page ici, puis
ajouter une ligne dans PAGES et une dans core/registry.py.
"""
from __future__ import annotations

from .caesar_page import CaesarPage
from .fingerprint_page import FingerprintPage
from .rsa_page import RsaPage
from .sha256_page import Sha256Page
from .substitution_page import SubstitutionPage
from .transposition_page import TranspositionPage
from .vigenere_page import VigenerePage

PAGES = {
    "caesar": (CaesarPage, "⟳"),
    "substitution": (SubstitutionPage, "⇄"),
    "transposition": (TranspositionPage, "▦"),
    "vigenere": (VigenerePage, "⚿"),
    "rsa": (RsaPage, "⚷"),
    "sha256": (Sha256Page, "#"),
    "fingerprint": (FingerprintPage, "◎"),
}
