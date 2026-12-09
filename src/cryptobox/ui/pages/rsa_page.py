from __future__ import annotations

from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QVBoxLayout

from ...core.models import CipherResult
from ..utils import field_label
from .base_page import DEFAULT_MODES, BasePage

MODES = DEFAULT_MODES + [("crack", "Casser")]

FIELDS = {
    "encrypt": (("p", "5"), ("q", "11"), ("e", "3")),
    "decrypt": (("n", "55"), ("d", "27")),
    "crack": (("n", "55"), ("e", "3")),
}

HINTS = {
    "encrypt": "Clé publique fabriquée à partir de p, q et e : n = p × q, φ = (p − 1)(q − 1), puis d.",
    "decrypt": "Clé privée (n, d) : m = c^d mod n.",
    "crack": "Clé publique (n, e) seule : on cherche p et q en essayant les diviseurs de n.",
}


class RsaPage(BasePage):
    message_label = "Message (mot A–Z ou nombres séparés par des espaces)"
    message_placeholder = "Ex. BSD  ou  1 2 27"

    def __init__(self, cipher, parent=None):
        super().__init__(cipher, MODES, parent)

    def build_inputs(self, layout) -> None:
        row = QHBoxLayout()
        self.labels, self.edits = [], []
        for _ in range(3):
            col = QVBoxLayout()
            label, edit = field_label(""), QLineEdit()
            edit.setValidator(QIntValidator(0, 10 ** 9, self))
            col.addWidget(label)
            col.addWidget(edit)
            row.addLayout(col)
            self.labels.append(label)
            self.edits.append(edit)
        layout.addLayout(row)
        self.key_hint = QLabel("", objectName="Hint", wordWrap=True)
        layout.addWidget(self.key_hint)

    def invalid_char(self, text: str):
        return None

    def clean(self, text: str) -> str:
        return " ".join(text.split())

    def on_mode_changed(self, mode: str) -> None:
        fields = FIELDS[mode]
        for i, (label, edit) in enumerate(zip(self.labels, self.edits)):
            visible = i < len(fields)
            label.setVisible(visible)
            edit.setVisible(visible)
            if visible:
                label.setText(fields[i][0])
                edit.setPlaceholderText(fields[i][1])
        self.key_widgets = self.edits[:len(fields)]
        self.key_hint.setText(HINTS[mode])

    def read_key(self) -> tuple[str, ...]:
        return tuple(edit.text() for edit in self.key_widgets)

    def execute(self, mode: str, message: str) -> CipherResult:
        if mode == "crack":
            return self.cipher.crack(message, self.read_key())
        return super().execute(mode, message)

    def success_text(self, result, mode) -> str:
        if mode == "crack":
            keys = result.extra["keys"]
            return f"Cassé : p = {keys.p}, q = {keys.q}, d = {keys.d}"
        return super().success_text(result, mode)
