from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ...core.models import Step
from ..animations.effects import fade_in


class StepsView(QWidget):
    """Liste numérotée d'étapes de transformation (apparition échelonnée)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._lay.setSpacing(10)

    def clear(self) -> None:
        while self._lay.count():
            item = self._lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def set_steps(self, steps: tuple[Step, ...]) -> None:
        self.clear()
        for i, step in enumerate(steps, start=1):
            item = QFrame()
            item.setObjectName("StepItem")
            row = QHBoxLayout(item)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(12)
            num = QLabel(str(i))
            num.setObjectName("StepNum")
            num.setFixedSize(22, 22)
            num.setAlignment(Qt.AlignCenter)
            body = QVBoxLayout()
            body.setSpacing(3)
            title = QLabel(step.title)
            title.setObjectName("StepTitle")
            body.addWidget(title)
            if step.detail:
                detail = QLabel(step.detail)
                detail.setObjectName("StepDetail")
                detail.setWordWrap(True)
                detail.setTextInteractionFlags(Qt.TextSelectableByMouse)
                body.addWidget(detail)
            row.addWidget(num, 0, Qt.AlignTop)
            row.addLayout(body, 1)
            self._lay.addWidget(item)
            fade_in(item, duration=300, offset=8, delay=90 * (i - 1))
