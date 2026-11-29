from __future__ import annotations

from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QLabel, QLineEdit

from ...core.analysis.bruteforce import brute_force_caesar, describe_bruteforce
from ...core.models import CipherResult
from ..components.bruteforce_view import BruteForceView
from ..utils import field_label
from .base_page import DEFAULT_MODES, BasePage

MODES = DEFAULT_MODES + [("bruteforce", "Force brute")]


class CaesarPage(BasePage):
    def __init__(self, cipher, parent=None):
        super().__init__(cipher, MODES, parent)

    def build_inputs(self, layout) -> None:
        self.key_label = field_label(self.cipher.key_label)
        self.key_edit = QLineEdit()
        self.key_edit.setPlaceholderText("3")
        self.key_edit.setValidator(QIntValidator(-9999, 9999, self))
        self.key_hint = QLabel(self.cipher.key_hint, objectName="Hint", wordWrap=True)
        self.key_widgets = [self.key_edit]
        for w in (self.key_label, self.key_edit, self.key_hint):
            layout.addWidget(w)

    def build_extras(self, layout) -> None:
        self.brute_view = BruteForceView()
        self.brute_view.copy_requested.connect(self.copy_text)
        layout.addWidget(self.brute_view)

    def on_mode_changed(self, mode: str) -> None:
        brute = mode == "bruteforce"
        for w in (self.key_label, self.key_edit, self.key_hint):
            w.setVisible(not brute)
        self.result_box.setVisible(not brute)
        self.copy_btn.setVisible(not brute)
        self.brute_view.setVisible(brute and self.brute_view.best_text.toPlainText() != "")

    def execute(self, mode: str, message: str) -> CipherResult:
        if mode != "bruteforce":
            return super().execute(mode, message)
        candidates = brute_force_caesar(message)
        return CipherResult(candidates[0].text, describe_bruteforce(candidates), {"candidates": candidates})

    def success_text(self, result, mode) -> str:
        if mode == "bruteforce":
            return f"Clé trouvée : k = {result.extra['candidates'][0].key}"
        return super().success_text(result, mode)

    def on_result(self, result, mode) -> None:
        if mode == "bruteforce":
            self.brute_view.show_candidates(result.extra["candidates"])
            self.brute_view.show()

    def on_clear(self) -> None:
        self.brute_view.hide()
        self.brute_view.best_text.clear()
