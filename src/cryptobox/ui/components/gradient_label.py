from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFont, QFontMetrics, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from ..theme import fonts
from ..theme.palette import color


class GradientLabel(QWidget):
    """Titre dont le texte est peint avec un dégradé cyan → violet."""

    def __init__(self, text: str, pixel_size: int = 56, parent=None):
        super().__init__(parent)
        self._text = text
        self._font = fonts.ui(pixel_size, bold=True)
        self._font.setLetterSpacing(QFont.AbsoluteSpacing, 1.5)
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)

    def sizeHint(self) -> QSize:
        fm = QFontMetrics(self._font)
        return QSize(fm.horizontalAdvance(self._text) + 12, fm.height() + 6)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setFont(self._font)
        grad = QLinearGradient(0, 0, self.width(), 0)
        grad.setColorAt(0, color("cyan"))
        grad.setColorAt(1, color("violet"))
        p.setPen(QPen(grad, 1))
        p.drawText(self.rect(), Qt.AlignLeft | Qt.AlignVCenter, self._text)
