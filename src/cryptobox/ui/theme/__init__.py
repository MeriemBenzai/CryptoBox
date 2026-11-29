from __future__ import annotations

from pathlib import Path
from string import Template

from . import fonts
from .palette import COLORS


def build_stylesheet() -> str:
    """Charge style.qss et remplace les $variables par la palette et les polices."""
    raw = (Path(__file__).parent / "style.qss").read_text(encoding="utf-8")
    return Template(raw).substitute(font_ui=fonts.FONT_UI, font_mono=fonts.FONT_MONO, **COLORS)
