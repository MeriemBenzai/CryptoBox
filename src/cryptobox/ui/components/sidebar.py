from __future__ import annotations

from PySide6.QtCore import QEasingCurve, Qt, QVariantAnimation, Signal
from PySide6.QtWidgets import QButtonGroup, QFrame, QLabel, QPushButton, QVBoxLayout

from ..theme.palette import COLORS
from ..utils import set_prop


class Sidebar(QFrame):
    """Navigation latérale repliable. `items` : (slug, libellé, icône)."""
    navigate = Signal(str)
    EXPANDED, COLLAPSED = 236, 70

    def __init__(self, items: list[tuple[str, str, str]], parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(self.EXPANDED)
        self._items = items
        self._collapsed = False
        self._auto_state: bool | None = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 22, 14, 14)
        lay.setSpacing(6)
        self.brand = QLabel(objectName="Brand")
        self.tagline = QLabel("Cryptographie classique", objectName="Tagline")
        lay.addWidget(self.brand)
        lay.addWidget(self.tagline)
        lay.addSpacing(22)

        self._group = QButtonGroup(self)
        self._buttons: dict[str, QPushButton] = {}
        for slug, label, icon in items:
            btn = QPushButton(objectName="NavButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, s=slug: self.navigate.emit(s))
            self._group.addButton(btn)
            self._buttons[slug] = btn
            lay.addWidget(btn)
        lay.addStretch(1)
        self.version = QLabel("TP 1 · Brique 1", objectName="Version")
        lay.addWidget(self.version)
        self.toggle_btn = QPushButton("«", objectName="CollapseBtn")
        self.toggle_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_btn.setToolTip("Réduire / agrandir la barre latérale")
        self.toggle_btn.clicked.connect(lambda: self.set_collapsed(not self._collapsed))
        lay.addWidget(self.toggle_btn)

        self._anim = QVariantAnimation(self, duration=240)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.valueChanged.connect(lambda v: self.setFixedWidth(int(v)))
        self._apply_texts()

    def set_active(self, slug: str) -> None:
        self._buttons[slug].setChecked(True)

    def set_collapsed(self, collapsed: bool, animate: bool = True) -> None:
        self._collapsed = collapsed
        target = self.COLLAPSED if collapsed else self.EXPANDED
        self._anim.stop()
        if animate:
            self._anim.setStartValue(self.width())
            self._anim.setEndValue(target)
            self._anim.start()
        else:
            self.setFixedWidth(target)
        self._apply_texts()

    def auto_collapse(self, narrow: bool) -> None:
        """Replie la barre quand la fenêtre est étroite (sans écraser un choix manuel)."""
        if narrow != self._auto_state:
            first = self._auto_state is None
            self._auto_state = narrow
            self.set_collapsed(narrow, animate=not first)

    def _apply_texts(self) -> None:
        c = self._collapsed
        for slug, label, icon in self._items:
            btn = self._buttons[slug]
            btn.setText(icon if c else f"{icon}    {label}")
            btn.setToolTip(label if c else "")
            set_prop(btn, "collapsed", c)
        accent = f"<span style='color:{COLORS['cyan']}'>{'B' if c else 'Box'}</span>"
        self.brand.setText(("C" if c else "Crypto") + accent)
        self.tagline.setVisible(not c)
        self.version.setVisible(not c)
        self.toggle_btn.setText("»" if c else "«")
