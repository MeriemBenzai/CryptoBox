from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QPushButton

from ..theme.palette import color


class GlowButton(QPushButton):
    """Bouton à halo animé au survol. variant : primary | ghost | small."""

    def __init__(self, text: str = "", variant: str = "primary", parent=None):
        super().__init__(text, parent)
        self.setProperty("variant", variant)
        self.setCursor(Qt.PointingHandCursor)
        self._glow = 26 if variant == "primary" else 16 if variant == "ghost" else 0
        if self._glow:
            self._shadow = QGraphicsDropShadowEffect(self)
            self._shadow.setColor(color("cyan", 0.55 if variant == "primary" else 0.35))
            self._shadow.setOffset(0, 0)
            self._shadow.setBlurRadius(0)
            self.setGraphicsEffect(self._shadow)
            self._anim = QPropertyAnimation(self._shadow, b"blurRadius", self)
            self._anim.setDuration(180)
            self._anim.setEasingCurve(QEasingCurve.OutCubic)

    def _glow_to(self, value: float) -> None:
        if not self._glow:
            return
        self._anim.stop()
        self._anim.setStartValue(self._shadow.blurRadius())
        self._anim.setEndValue(value)
        self._anim.start()

    def enterEvent(self, event):
        if self.isEnabled():
            self._glow_to(self._glow)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._glow_to(0)
        super().leaveEvent(event)
