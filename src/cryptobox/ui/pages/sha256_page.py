from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QGridLayout, QLabel, QVBoxLayout, QWidget

from ...core.ciphers.sha256 import hash_file
from ..components.buttons import GlowButton
from ..utils import set_prop
from .base_page import BasePage

MODES = [("encrypt", "Empreinte"), ("decrypt", "Retrouver le mot de passe")]

MESSAGE_LABELS = {
    "encrypt": "Texte (exactement tel quel : majuscules, espaces, vide…)",
    "decrypt": "Empreinte SHA-256 d'un mot de passe de 4 lettres majuscules",
}


class Sha256Page(BasePage):
    message_placeholder = "Ex. abc"
    uppercase = False

    def __init__(self, cipher, parent=None):
        super().__init__(cipher, MODES, parent)
        self.clean_btn.hide()
        self.add_footer("Fichiers", self._build_files())

    def _build_files(self) -> QWidget:
        box = QWidget()
        lay = QVBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        self.digests: list[str | None] = [None, None]
        self.file_labels: list[QLabel] = []
        for i, name in enumerate(("Fichier A", "Fichier B")):
            btn = GlowButton(f"{name}…", "ghost")
            btn.clicked.connect(lambda _=False, i=i: self._pick(i))
            label = QLabel("Aucun fichier choisi", objectName="Mono", wordWrap=True)
            grid.addWidget(btn, i, 0)
            grid.addWidget(label, i, 1)
            self.file_labels.append(label)
        lay.addLayout(grid)
        self.compare_label = QLabel("Choisissez deux fichiers pour les comparer.", objectName="Hint")
        lay.addWidget(self.compare_label)
        return box

    def _pick(self, i: int) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Choisir un fichier")
        if not path:
            return
        try:
            digest = hash_file(path)
        except OSError as exc:
            self.notify.emit(f"Lecture impossible : {exc}", "error")
            return
        self.digests[i] = digest
        self.file_labels[i].setText(f"{Path(path).name}\n{digest}")
        self._compare()

    def _compare(self) -> None:
        if None in self.digests:
            return
        same = self.digests[0] == self.digests[1]
        self.compare_label.setText("Identiques : même empreinte." if same
                                   else "Modifiés : les empreintes diffèrent.")
        set_prop(self.compare_label, "kind", "ok" if same else "error")

    def invalid_char(self, text: str):
        return None

    def on_mode_changed(self, mode: str) -> None:
        self.message_edit.setPlaceholderText("Ex. abc" if mode == "encrypt" else "Ex. 49d9777d…")
        self.message_title.setText(MESSAGE_LABELS[mode])

    def success_text(self, result, mode) -> str:
        return "Empreinte calculée" if mode == "encrypt" else f"Mot de passe trouvé : {result.text}"
