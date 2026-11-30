from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel

from ...core.analysis.vigenere_breaker import (MAX_LENGTH, MIN_LENGTH, break_unknown_length,
                                               break_with_length, describe_break)
from ...core.ciphers.vigenere import normalize
from ...core.models import CipherResult
from ..components.inputs import UpperLineEdit
from ..utils import field_label
from .base_page import DEFAULT_MODES, BasePage

MODES = DEFAULT_MODES + [("break", "Casser")]
UNKNOWN = 0


class VigenerePage(BasePage):
    message_label = "Message (texte libre : espaces et ponctuation recopiés)"
    message_placeholder = "Ex. ATTAQUE A L'AUBE"

    def __init__(self, cipher, parent=None):
        super().__init__(cipher, MODES, parent)

    def build_inputs(self, layout) -> None:
        self.key_label = field_label(self.cipher.key_label)
        self.key_edit = UpperLineEdit("CLE")
        self.key_hint = QLabel(self.cipher.key_hint, objectName="Hint", wordWrap=True)

        self.length_label = field_label("Longueur de la clé L")
        row = QHBoxLayout()
        self.length_box = QComboBox()
        self.length_box.addItem(f"Inconnue (essai de L = {MIN_LENGTH} à {MAX_LENGTH})", UNKNOWN)
        for n in range(1, 21):
            self.length_box.addItem(str(n), n)
        row.addWidget(self.length_box)
        row.addStretch(1)
        self.length_hint = QLabel(
            "Chaque colonne est un César : sa lettre la plus fréquente est un E chiffré.",
            objectName="Hint", wordWrap=True)

        self.key_widgets = [self.key_edit]
        for w in (self.key_label, self.key_edit, self.key_hint, self.length_label):
            layout.addWidget(w)
        layout.addLayout(row)
        layout.addWidget(self.length_hint)
        self._key_row = (self.key_label, self.key_edit, self.key_hint)
        self._length_row = (self.length_label, self.length_box, self.length_hint)

    def invalid_char(self, text: str):
        return None

    def clean(self, text: str) -> str:
        return normalize(text)

    def on_mode_changed(self, mode: str) -> None:
        breaking = mode == "break"
        for w in self._key_row:
            w.setVisible(not breaking)
        for w in self._length_row:
            w.setVisible(breaking)

    def execute(self, mode: str, message: str) -> CipherResult:
        if mode != "break":
            return super().execute(mode, message)
        length = self.length_box.currentData()
        if length == UNKNOWN:
            result, trials = break_unknown_length(message)
        else:
            result, trials = break_with_length(message, length), None
        return CipherResult(result.plaintext, describe_break(result, trials), {"break": result})

    def success_text(self, result, mode) -> str:
        if mode == "break":
            found = result.extra["break"]
            return f"Clé trouvée : {found.key} (L = {found.length})"
        return super().success_text(result, mode)
