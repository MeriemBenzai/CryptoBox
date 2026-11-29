from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QParallelAnimationGroup, QPoint, QPropertyAnimation, QTimer
from PySide6.QtWidgets import QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel

from ..utils import set_prop


class Toast(QFrame):
    """Notification qui glisse depuis le coin inférieur droit de son parent."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("Toast")
        self._label = QLabel(wordWrap=True)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.addWidget(self._label)
        self._opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity)
        self._timer = QTimer(self, singleShot=True, interval=2600)
        self._timer.timeout.connect(self._fade_out)
        self._group: QParallelAnimationGroup | None = None
        self.hide()

    def show_message(self, text: str, kind: str = "info") -> None:
        self._label.setText(text)
        set_prop(self, "kind", kind)
        width = min(380, self._label.fontMetrics().horizontalAdvance(text) + 60)
        self.setFixedWidth(max(180, width))
        self.setFixedHeight(self.layout().heightForWidth(self.width()))
        parent = self.parentWidget()
        end = QPoint(parent.width() - self.width() - 24, parent.height() - self.height() - 24)
        if self._group:
            self._group.stop()
        self.move(end + QPoint(50, 0))
        self._opacity.setOpacity(0.0)
        self.show()
        self.raise_()
        self._group = QParallelAnimationGroup(self)
        slide = QPropertyAnimation(self, b"pos", self._group)
        slide.setDuration(320)
        slide.setStartValue(end + QPoint(50, 0))
        slide.setEndValue(end)
        slide.setEasingCurve(QEasingCurve.OutCubic)
        fade = QPropertyAnimation(self._opacity, b"opacity", self._group)
        fade.setDuration(260)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        self._group.start()
        self._timer.start()

    def _fade_out(self) -> None:
        self._group = QParallelAnimationGroup(self)
        fade = QPropertyAnimation(self._opacity, b"opacity", self._group)
        fade.setDuration(260)
        fade.setStartValue(self._opacity.opacity())
        fade.setEndValue(0.0)
        self._group.finished.connect(self.hide)
        self._group.start()
