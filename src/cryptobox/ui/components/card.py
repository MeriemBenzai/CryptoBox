from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, Signal, Property
from PySide6.QtGui import QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QFrame

from ..theme.palette import blend, color


class Card(QFrame):
    """Carte aux coins arrondis ; la bordure s'illumine au survol si `hoverable`."""
    clicked = Signal()

    def __init__(self, parent=None, hoverable: bool = False, clickable: bool = False):
        super().__init__(parent)
        self._hoverable = hoverable or clickable
        self._clickable = clickable
        self._hover = 0.0
        self._anim = QPropertyAnimation(self, b"hoverProgress", self)
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        if clickable:
            self.setCursor(Qt.PointingHandCursor)

    def _get_hover(self) -> float:
        return self._hover

    def _set_hover(self, value: float) -> None:
        self._hover = value
        self.update()

    hoverProgress = Property(float, _get_hover, _set_hover)

    def _animate_to(self, target: float) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(target)
        self._anim.start()

    def enterEvent(self, event):
        if self._hoverable:
            self._animate_to(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self._hoverable:
            self._animate_to(0.0)
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._clickable and event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit()
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        h = self._hover
        grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
        grad.setColorAt(0, blend("surface", "surface_hi", h))
        grad.setColorAt(1, blend("surface", "surface", 0))
        p.setBrush(grad)
        p.setPen(QPen(blend("border", "cyan", h), 1.2))
        p.drawRoundedRect(rect, 14, 14)
        if h > 0:  # fin liseré lumineux en haut
            p.setPen(QPen(color("cyan", 0.55 * h), 1.5))
            p.drawLine(rect.left() + 18, rect.top() + 0.5, rect.right() - 18, rect.top() + 0.5)
