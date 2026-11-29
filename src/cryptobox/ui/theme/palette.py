"""Palette « Midnight Cipher » : l'unique endroit où définir les couleurs."""
from __future__ import annotations

from PySide6.QtGui import QColor

COLORS = {
    "bg": "#0B0F1A",
    "surface": "#111827",
    "surface_alt": "#0D1320",
    "surface_hi": "#161E2E",
    "border": "#1F2937",
    "border_hi": "#2A3547",
    "cyan": "#22D3EE",
    "violet": "#8B5CF6",
    "success": "#34D399",
    "error": "#F87171",
    "warning": "#FBBF24",
    "text": "#E5E7EB",
    "text_dim": "#94A3B8",
}


def color(name: str, alpha: float = 1.0) -> QColor:
    c = QColor(COLORS[name])
    c.setAlphaF(alpha)
    return c


def blend(a: str, b: str, t: float, alpha: float = 1.0) -> QColor:
    """Interpolation linéaire entre deux couleurs de la palette."""
    ca, cb = QColor(COLORS[a]), QColor(COLORS[b])
    t = max(0.0, min(1.0, t))
    out = QColor(
        round(ca.red() + (cb.red() - ca.red()) * t),
        round(ca.green() + (cb.green() - ca.green()) * t),
        round(ca.blue() + (cb.blue() - ca.blue()) * t),
    )
    out.setAlphaF(alpha)
    return out
