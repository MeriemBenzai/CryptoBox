from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QGridLayout, QLabel, QVBoxLayout, QWidget

from ..components.card import Card
from ..components.gradient_label import GradientLabel
from ..utils import scroll_body, section


class ToolCard(Card):
    def __init__(self, slug: str, name: str, text: str, icon: str):
        super().__init__(clickable=True)
        self.slug = slug
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 22, 22, 20)
        lay.setSpacing(10)
        chip = QLabel(icon, objectName="IconChip", alignment=Qt.AlignCenter)
        chip.setFixedSize(48, 48)
        lay.addWidget(chip)
        lay.addSpacing(4)
        lay.addWidget(QLabel(name, objectName="CardTitle"))
        lay.addWidget(QLabel(text, objectName="CardText", wordWrap=True), 1)
        lay.addSpacing(6)
        lay.addWidget(QLabel("Ouvrir  →", objectName="CardLink"))
        self.setMinimumHeight(210)


class DashboardPage(QWidget):
    open_tool = Signal(str)

    def __init__(self, entries, parent=None):
        """entries : liste de (cipher, icône)."""
        super().__init__(parent)
        lay = scroll_body(self, (40, 40, 40, 32), 14)

        lay.addWidget(QLabel("TP 1  ·  BRIQUE 1  ·  LE MESSAGE À TROIS COUCHES", objectName="Tag"), 0, Qt.AlignLeft)
        lay.addWidget(GradientLabel("CryptoBox", 58))
        intro = QLabel(
            "Une boîte à outils de cryptographie classique, entièrement codée à la main. "
            "Chiffrez, déchiffrez et cassez des messages avec trois algorithmes, "
            "et regardez chaque transformation se dérouler étape par étape.",
            objectName="PageSubtitle", wordWrap=True)
        intro.setMaximumWidth(720)
        lay.addWidget(intro)
        lay.addSpacing(18)
        lay.addWidget(section("Accès rapide"))

        self._grid = QGridLayout()
        self._grid.setSpacing(18)
        self._cards = [ToolCard(c.slug, c.name, c.description, icon) for c, icon in entries]
        for card in self._cards:
            card.clicked.connect(lambda s=card.slug: self.open_tool.emit(s))
        lay.addLayout(self._grid)
        lay.addSpacing(10)

        conv = Card()
        cl = QVBoxLayout(conv)
        cl.setContentsMargins(22, 18, 22, 18)
        cl.setSpacing(6)
        cl.addWidget(section("Conventions"))
        for line in ("Messages : lettres majuscules A–Z uniquement, sans espaces ni accents.",
                     "César : C = (M + k) mod 26   ·   Substitution : A → 1re lettre de la clé, B → 2e…",
                     "Transposition : lignes sous le mot-clé, complétées par des X, colonnes lues dans l'ordre alphabétique."):
            cl.addWidget(QLabel(line, objectName="Hint", wordWrap=True))
        lay.addWidget(conv)
        lay.addStretch(1)
        self._cols = 0
        self._reflow()

    def _reflow(self) -> None:
        cols = 3 if self.width() >= 900 else 2 if self.width() >= 620 else 1
        if cols == self._cols:
            return
        self._cols = cols
        for card in self._cards:
            self._grid.removeWidget(card)
        for i, card in enumerate(self._cards):
            self._grid.addWidget(card, i // cols, i % cols)
        for c in range(3):
            self._grid.setColumnStretch(c, 1 if c < cols else 0)

    def resizeEvent(self, event):
        self._reflow()
        super().resizeEvent(event)
