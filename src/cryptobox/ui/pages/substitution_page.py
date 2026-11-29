from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel

from ...core.alphabet import ALPHABET
from ...core.ciphers.substitution import random_key
from ...core.validation import diagnose_substitution_key
from ..components.buttons import GlowButton
from ..components.inputs import UpperLineEdit
from ..components.substitution_table import SubstitutionTable
from ..utils import field_label, set_prop
from .base_page import BasePage


class SubstitutionPage(BasePage):
    def build_inputs(self, layout) -> None:
        layout.addWidget(field_label(self.cipher.key_label))
        row = QHBoxLayout()
        self.key_edit = UpperLineEdit("QWERTYUIOPASDFGHJKLZXCVBNM")
        self.key_edit.setMaxLength(40)
        self.random_btn = GlowButton("Aléatoire", "ghost")
        self.random_btn.setToolTip("Générer une clé valide au hasard")
        self.random_btn.clicked.connect(lambda: self.key_edit.setText(random_key()))
        row.addWidget(self.key_edit, 1)
        row.addWidget(self.random_btn)
        layout.addLayout(row)
        self.key_hint = QLabel(self.cipher.key_hint, objectName="Hint", wordWrap=True)
        layout.addWidget(self.key_hint)
        self.key_widgets = [self.key_edit]
        self.key_edit.textChanged.connect(self._key_changed)

        self.table = SubstitutionTable()
        self.add_footer("Table de correspondance", self.table)

    def _key_changed(self, key: str) -> None:
        diag = diagnose_substitution_key(key)
        if key:
            self.key_hint.setText(diag.message())
            set_prop(self.key_hint, "kind", "ok" if diag.is_valid else "error")
        else:
            self.key_hint.setText(self.cipher.key_hint)
            set_prop(self.key_hint, "kind", "")
        set_prop(self.key_edit, "invalid", False)
        self.table.set_key(key, set(diag.duplicates))
        self._refresh_highlight()

    def on_message_changed(self) -> None:
        if hasattr(self, "table"):
            self._refresh_highlight()

    def on_mode_changed(self, mode: str) -> None:
        self._refresh_highlight()

    def _refresh_highlight(self) -> None:
        """Surligne les lettres du message (et leurs correspondantes si la clé est valide)."""
        letters = {c for c in self.message_edit.toPlainText() if c in ALPHABET}
        key = self.key_edit.text()
        valid = diagnose_substitution_key(key).is_valid
        if self.toggle.mode() == "encrypt":
            top, bottom = letters, ({key[i] for i, a in enumerate(ALPHABET) if a in letters} if valid else set())
        else:
            bottom, top = letters, ({ALPHABET[i] for i, k in enumerate(key) if k in letters} if valid else set())
        self.table.set_highlight(top, bottom)

    def on_clear(self) -> None:
        self._refresh_highlight()
