from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, QSize, Qt, QTimer, Signal, Property
from PySide6.QtGui import QLinearGradient, QPainter, QFontMetrics
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget, QSizePolicy

from ...core.analysis.bruteforce import Candidate, is_decisive
from ..animations.effects import fade_in
from ..theme.palette import color
from ..utils import set_prop
from .buttons import GlowButton
from .card import Card


class ScoreBar(QWidget):
    """Barre de score dont le remplissage s'anime."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(8)
        self.setMinimumWidth(80)
        self._value = 0.0
        self._target = 0.0
        self._anim = QPropertyAnimation(self, b"value", self)
        self._anim.setDuration(520)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)

    def _get(self) -> float:
        return self._value

    def _set(self, v: float) -> None:
        self._value = v
        self.update()

    value = Property(float, _get, _set)

    def animate_to(self, target: float, delay: int = 0) -> None:
        self._target = target
        self._value = 0.0

        def go():
            try:
                self._anim.stop()
                self._anim.setStartValue(0.0)
                self._anim.setEndValue(target)
                self._anim.start()
            except RuntimeError:  # ligne supprimée (nouvelle force brute) avant le délai
                pass
        QTimer.singleShot(delay, go)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        p.setPen(Qt.NoPen)
        p.setBrush(color("border"))
        p.drawRoundedRect(r, 4, 4)
        w = r.width() * max(0.0, min(1.0, self._value))
        if w > 1:
            grad = QLinearGradient(r.topLeft(), r.topRight())
            grad.setColorAt(0, color("cyan"))
            grad.setColorAt(1, color("violet"))
            p.setBrush(grad)
            p.drawRoundedRect(QRectF(r.left(), r.top(), w, r.height()), 4, 4)


class ElidedLabel(QLabel):
    """Label monoligne qui coupe le texte avec « … » selon la largeur disponible."""

    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self._full = text
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)

    def minimumSizeHint(self) -> QSize:
        return QSize(40, super().minimumSizeHint().height())

    def paintEvent(self, event):
        p = QPainter(self)
        p.setFont(self.font())
        p.setPen(color("text"))
        text = QFontMetrics(self.font()).elidedText(self._full, Qt.ElideRight, self.width())
        p.drawText(self.rect(), Qt.AlignVCenter | Qt.AlignLeft, text)


class CandidateRow(QFrame):
    clicked = Signal(str)

    def __init__(self, rank: int, candidate: Candidate, parent=None):
        super().__init__(parent)
        self.setObjectName("CandidateRow")
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Cliquer pour copier ce texte")
        self._text = candidate.text
        row = QHBoxLayout(self)
        row.setContentsMargins(8, 6, 8, 6)
        row.setSpacing(12)
        key = QLabel(f"k = {candidate.key:>2}")
        key.setObjectName("MiniKey")
        key.setFixedWidth(52)
        self.text = ElidedLabel(candidate.text)
        self.text.setObjectName("Mono")
        self.bar = ScoreBar()
        self.bar.setFixedWidth(110)
        row.addWidget(key)
        row.addWidget(self.text, 1)
        row.addWidget(self.bar)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._text)
        super().mouseReleaseEvent(event)


class BruteForceView(QWidget):
    """Affiche la meilleure candidate en grand et les 24 autres dans un panneau replié."""
    copy_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        self.best_card = Card()
        bl = QVBoxLayout(self.best_card)
        bl.setContentsMargins(18, 16, 18, 16)
        bl.setSpacing(10)
        head = QHBoxLayout()
        self.key_chip = QLabel("k = ?", objectName="KeyChip")
        self.title = QLabel("MEILLEURE CANDIDATE", objectName="SectionTitle")
        self.confidence = QLabel("", objectName="Hint", wordWrap=True)
        self.confidence.setMinimumWidth(0)
        head.addWidget(self.key_chip)
        head.addWidget(self.title)
        head.addStretch(1)
        head.addWidget(self.confidence, 0)
        self.best_text = QPlainTextEdit(objectName="ResultBox", readOnly=True)
        self.best_text.setFixedHeight(76)
        self.copy_btn = GlowButton("Copier ce texte", "ghost")
        self.copy_btn.clicked.connect(lambda: self.copy_requested.emit(self.best_text.toPlainText()))
        bl.addLayout(head)
        bl.addWidget(self.best_text)
        bl.addWidget(self.copy_btn, 0, Qt.AlignLeft)
        root.addWidget(self.best_card)

        self.expand_btn = QPushButton("", objectName="ExpandBtn")
        self.expand_btn.setCursor(Qt.PointingHandCursor)
        self.expand_btn.clicked.connect(self._toggle)
        root.addWidget(self.expand_btn)

        self.list_box = QWidget()
        self.list_lay = QVBoxLayout(self.list_box)
        self.list_lay.setContentsMargins(0, 0, 0, 0)
        self.list_lay.setSpacing(2)
        self.list_box.setMaximumHeight(0)
        root.addWidget(self.list_box)

        self._expanded = False
        self._others: list[Candidate] = []
        self._anim = QPropertyAnimation(self.list_box, b"maximumHeight", self)
        self._anim.setDuration(380)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._rows: list[CandidateRow] = []
        self.hide()

    def show_candidates(self, candidates: list[Candidate]) -> None:
        best, self._others = candidates[0], candidates[1:]
        self.key_chip.setText(f"k = {best.key}")
        self.best_text.setPlainText(best.text)
        decisive = is_decisive(candidates)
        self.confidence.setText("Résultat net" if decisive else "Résultat incertain")
        set_prop(self.confidence, "kind", "ok" if decisive else "error")

        for row in self._rows:
            row.deleteLater()
        self._rows = []
        low = candidates[-1].score
        span = max(1e-9, best.score - low)
        for i, cand in enumerate(self._others, start=1):
            row = CandidateRow(i, cand)
            row.clicked.connect(self.copy_requested)
            self.list_lay.addWidget(row)
            self._rows.append(row)
            row._target = (cand.score - low) / span
        self._expanded = False
        self.list_box.setMaximumHeight(0)
        self._update_button()
        fade_in(self.best_card, 320, offset=10)

    def _update_button(self) -> None:
        arrow = "▴" if self._expanded else "▾"
        verb = "Masquer" if self._expanded else "Voir"
        self.expand_btn.setText(f"{arrow}  {verb} les {len(self._others)} autres candidates")

    def _toggle(self) -> None:
        self._expanded = not self._expanded
        self._update_button()
        self._anim.stop()
        self._anim.setStartValue(self.list_box.maximumHeight())
        if self._expanded:
            self.list_box.setMaximumHeight(16777215)
            target = self.list_lay.sizeHint().height()
            self.list_box.setMaximumHeight(self._anim.startValue())
            self._anim.setEndValue(target)
            self._anim.finished.connect(self._release_height)
            for i, row in enumerate(self._rows):
                row.bar.animate_to(row._target, delay=60 + i * 22)
        else:
            self._anim.setEndValue(0)
        self._anim.start()

    def _release_height(self) -> None:
        try:
            self._anim.finished.disconnect(self._release_height)
        except (RuntimeError, TypeError):
            pass
        if self._expanded:
            self.list_box.setMaximumHeight(16777215)
