from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel

from ..components.buttons import GlowButton
from ..components.inputs import UpperLineEdit
from ..components.transposition_grid import TranspositionGrid
from ..utils import field_label
from .base_page import BasePage


class TranspositionPage(BasePage):
    def build_inputs(self, layout) -> None:
        layout.addWidget(field_label(self.cipher.key_label))
        self.key_edit = UpperLineEdit("PORTE")
        layout.addWidget(self.key_edit)
        layout.addWidget(QLabel(self.cipher.key_hint, objectName="Hint", wordWrap=True))
        self.key_widgets = [self.key_edit]

        self.grid = TranspositionGrid()
        controls = QHBoxLayout()
        replay = GlowButton("↻ Rejouer", "small")
        skip = GlowButton("Passer à la fin", "small")
        replay.clicked.connect(self.grid.replay)
        skip.clicked.connect(self.grid.skip)
        controls.addWidget(replay)
        controls.addWidget(skip)
        self.add_footer("Grille de transposition", self.grid, controls)

    def on_result(self, result, mode) -> None:
        self.grid.show_layout(result.extra["layout"], mode)

    def on_clear(self) -> None:
        self.grid.clear()
