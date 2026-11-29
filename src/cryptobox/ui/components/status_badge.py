from __future__ import annotations

from PySide6.QtWidgets import QLabel

from ..utils import set_prop


class StatusBadge(QLabel):
    """Pastille de statut : idle | ok | error | warn."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StatusBadge")
        self.set_status("idle", "Prêt")

    def set_status(self, kind: str, text: str) -> None:
        self.setText(f"●  {text}")
        set_prop(self, "kind", kind)
