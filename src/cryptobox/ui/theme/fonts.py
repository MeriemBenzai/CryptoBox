"""Chargement des polices. Dépose Inter / JetBrains Mono (.ttf) dans theme/fonts/ pour les utiliser."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QFont, QFontDatabase

_UI_CANDIDATES = ["Inter", "Segoe UI", "Helvetica Neue", "Arial"]
_MONO_CANDIDATES = ["JetBrains Mono", "Cascadia Mono", "Consolas", "DejaVu Sans Mono", "Courier New"]

FONT_UI = "Segoe UI"
FONT_MONO = "Consolas"


def load_fonts() -> None:
    global FONT_UI, FONT_MONO
    for ttf in (Path(__file__).parent / "fonts").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(ttf))
    families = set(QFontDatabase.families())
    FONT_UI = next((f for f in _UI_CANDIDATES if f in families), FONT_UI)
    FONT_MONO = next((f for f in _MONO_CANDIDATES if f in families), FONT_MONO)


def _font(family: str, pixel_size: int, bold: bool) -> QFont:
    font = QFont(family)
    font.setPixelSize(max(1, pixel_size))
    font.setBold(bold)
    return font


def mono(pixel_size: int, bold: bool = False) -> QFont:
    return _font(FONT_MONO, pixel_size, bold)


def ui(pixel_size: int, bold: bool = False) -> QFont:
    return _font(FONT_UI, pixel_size, bold)
