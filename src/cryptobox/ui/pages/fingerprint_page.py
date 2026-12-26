from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QDoubleSpinBox, QFileDialog, QGridLayout, QLabel

from ...core.ciphers.fingerprint import DATABASE, THRESHOLD
from ..components.buttons import GlowButton
from ..utils import field_label
from .base_page import BasePage

MODES = [("encrypt", "Vérifier (1 contre 1)"), ("decrypt", "Identifier (1 contre N)")]
FIELDS = {"trace": "Trace…", "print": "Empreinte…", "folder": "Base…"}
IMAGES = "Images (*.png *.jpg *.jpeg *.bmp)"


class FingerprintPage(BasePage):
    def __init__(self, cipher, parent=None):
        super().__init__(cipher, MODES, parent)
        for w in (self.message_title, self.message_edit, self.counter, self.clean_btn):
            w.hide()

    def build_inputs(self, layout) -> None:
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        self.rows = {}
        for i, (field, text) in enumerate(FIELDS.items()):
            button, label = GlowButton(text, "ghost"), QLabel(objectName="Mono", wordWrap=True)
            button.clicked.connect(lambda _=False, f=field: self._pick(f))
            grid.addWidget(button, i, 0)
            grid.addWidget(label, i, 1)
            self.rows[field] = (button, label)
        self.threshold = QDoubleSpinBox(minimum=0, maximum=1, singleStep=0.01, decimals=2, value=THRESHOLD,
                                        buttonSymbols=QDoubleSpinBox.NoButtons)
        grid.addWidget(field_label("Seuil"), len(FIELDS), 0)
        grid.addWidget(self.threshold, len(FIELDS), 1)
        layout.addLayout(grid)
        self.on_clear()

    def _pick(self, field: str) -> None:
        if field == "folder":
            path = QFileDialog.getExistingDirectory(self, "Choisir la base d'empreintes")
        else:
            path, _ = QFileDialog.getOpenFileName(self, "Choisir une image", "", IMAGES)
        if path:
            self._set_path(field, path)

    def _set_path(self, field: str, path: str) -> None:
        self.paths[field] = path
        self.rows[field][1].setText(Path(path).name if path else "Aucune image choisie")

    def on_clear(self) -> None:
        self.paths = {}
        for field, path in (("trace", ""), ("print", ""), ("folder", str(DATABASE))):
            self._set_path(field, path)

    def on_mode_changed(self, mode: str) -> None:
        for field, shown in (("print", mode == "encrypt"), ("folder", mode == "decrypt")):
            for w in self.rows[field]:
                w.setVisible(shown)

    def execute(self, mode: str, message: str):
        run, field = (self.cipher.encrypt, "print") if mode == "encrypt" else (self.cipher.decrypt, "folder")
        return run(self.paths["trace"], (self.paths[field], self.threshold.value()))

    def success_text(self, result, mode) -> str:
        return f"Meilleur score : {result.extra['score']:.3f}" if mode == "decrypt" else f"Score : {result.extra['score']:.3f}"
