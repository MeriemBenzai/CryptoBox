from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QPushButton


class SegmentedToggle(QFrame):
    """Bascule à plusieurs choix exclusifs (ex. Chiffrer / Déchiffrer)."""
    changed = Signal(str)

    def __init__(self, options: list[tuple[str, str]], parent=None):
        super().__init__(parent)
        self.setObjectName("Segmented")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(4)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: dict[str, QPushButton] = {}
        for i, (key, label) in enumerate(options):
            btn = QPushButton(label)
            btn.setObjectName("SegButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setChecked(i == 0)
            btn.clicked.connect(lambda _=False, k=key: self.changed.emit(k))
            self._group.addButton(btn)
            self._buttons[key] = btn
            lay.addWidget(btn, 1)
        self._current = options[0][0]
        self.changed.connect(lambda k: setattr(self, "_current", k))

    def mode(self) -> str:
        return self._current
