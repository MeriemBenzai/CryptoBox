from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QWidget

from ...core.alphabet import ALPHABET
from ..theme import fonts
from ..theme.palette import color


class SubstitutionTable(QWidget):
    """Deux rangées : alphabet clair (haut) et alphabet de la clé (bas)."""
    MAX_CELL = 40

    def __init__(self, parent=None):
        super().__init__(parent)
        self._key = ""
        self._duplicates: set[str] = set()
        self._top: set[str] = set()
        self._bottom: set[str] = set()
        self._update_height()

    def set_key(self, key: str, duplicates: set[str] | None = None) -> None:
        self._key = key
        self._duplicates = duplicates or set()
        self.update()

    def set_highlight(self, top: set[str], bottom: set[str]) -> None:
        self._top, self._bottom = top, bottom
        self.update()

    def _cell(self) -> float:
        return max(16.0, min(self.MAX_CELL, (self.width() - 8) / 26))

    def _update_height(self) -> None:
        cw = self._cell()
        self.setFixedHeight(int(2 * cw + 2 * 20 + 22))

    def resizeEvent(self, event):
        self._update_height()
        super().resizeEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cw = self._cell()
        x0 = (self.width() - 26 * cw) / 2
        cap = fonts.ui(10, bold=True)
        p.setFont(cap)
        p.setPen(color("text_dim"))
        y_top = 18
        y_bot = y_top + cw + 22
        p.drawText(QRectF(x0, 0, 200, 16), Qt.AlignLeft | Qt.AlignVCenter, "ALPHABET CLAIR")
        p.drawText(QRectF(x0, y_top + cw + 4, 200, 16), Qt.AlignLeft | Qt.AlignVCenter, "ALPHABET DE LA CLÉ")
        letter_font = fonts.mono(int(cw * 0.46), bold=True)
        for i, letter in enumerate(ALPHABET):
            x = x0 + i * cw
            key_letter = self._key[i] if i < len(self._key) and self._key[i] in ALPHABET else ""
            self._draw_cell(p, QRectF(x + 1.5, y_top, cw - 3, cw), letter, letter_font,
                            letter in self._top, False, "text")
            dup = key_letter in self._duplicates
            self._draw_cell(p, QRectF(x + 1.5, y_bot, cw - 3, cw), key_letter or "·", letter_font,
                            key_letter in self._bottom, dup, "cyan" if key_letter else "text_dim")

    @staticmethod
    def _draw_cell(p, rect, text, font, highlighted, error, text_color):
        if error:
            p.setPen(QPen(color("error"), 1.4))
            p.setBrush(color("error", 0.15))
        elif highlighted:
            p.setPen(QPen(color("cyan"), 1.4))
            p.setBrush(color("cyan", 0.20))
        else:
            p.setPen(QPen(color("border_hi"), 1))
            p.setBrush(color("surface_hi"))
        p.drawRoundedRect(rect, 6, 6)
        p.setFont(font)
        p.setPen(color("error") if error else color(text_color))
        p.drawText(rect, Qt.AlignCenter, text)
