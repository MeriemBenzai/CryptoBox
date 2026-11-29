from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QRectF, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QWidget

from ...core.ciphers.transposition import TranspositionLayout
from ..theme import fonts
from ..theme.palette import blend, color

Event = tuple[str, int, int]  # (type, ligne, colonne)
WRAP = int(Qt.TextWrapAnywhere.value)
OUT_FLAGS = int(Qt.AlignLeft.value) | int(Qt.AlignTop.value) | WRAP


def build_events(data: TranspositionLayout, mode: str) -> list[Event]:
    """Séquence d'événements de l'animation (écriture, numérotation, lecture)."""
    n, rows, order = data.n_cols, data.n_rows, data.column_order
    badges: list[Event] = [("badge", -1, c) for c in order]
    if mode == "encrypt":
        return ([("cell", r, c) for r in range(rows) for c in range(n)] + badges
                + [("read", r, c) for c in order for r in range(rows)])
    # Déchiffrement : parcours inverse (colonnes remplies dans l'ordre alphabétique, lecture en lignes)
    return (badges + [("cell", r, c) for c in order for r in range(rows)]
            + [("read", r, c) for r in range(rows) for c in range(n)])


class TranspositionGrid(QWidget):
    """Grille de transposition animée : suit le parcours des lettres pas à pas."""
    MAX_CELL = 52
    MARGIN = 14
    finished = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._data: TranspositionLayout | None = None
        self._mode = "encrypt"
        self._events: list[Event] = []
        self._step = 0
        self._anim = QVariantAnimation(self)
        self._anim.setEasingCurve(QEasingCurve.Linear)
        self._anim.valueChanged.connect(self._on_value)
        self._anim.finished.connect(self._on_done)
        self.setMinimumHeight(120)

    # --- API ---
    def clear(self) -> None:
        self._anim.stop()
        self._data, self._events, self._step = None, [], 0
        self._update_height()
        self.update()

    def show_layout(self, data: TranspositionLayout, mode: str, animate: bool = True) -> None:
        self._data, self._mode = data, mode
        self._events = build_events(data, mode)
        self._update_height()
        self.replay() if animate else self.skip()

    def replay(self) -> None:
        if not self._data:
            return
        self._anim.stop()
        self._step = 0
        total = len(self._events)
        self._anim.setStartValue(0)
        self._anim.setEndValue(total)
        self._anim.setDuration(max(1600, min(7000, total * 55)))
        self._anim.start()

    def skip(self) -> None:
        self._anim.stop()
        self._step = len(self._events)
        self.update()

    # --- animation ---
    def _on_value(self, value) -> None:
        self._step = int(value)
        self.update()

    def _on_done(self) -> None:
        self._step = len(self._events)
        self.update()
        self.finished.emit()

    # --- géométrie ---
    def _cell(self) -> float:
        n = self._data.n_cols if self._data else 1
        return max(18.0, min(self.MAX_CELL, (self.width() - 2 * self.MARGIN) / n))

    def _output_height(self) -> int:
        if not self._data:
            return 0
        total = self._data.n_cols * self._data.n_rows
        fm = QFontMetrics(self._out_font())
        width = max(100, self.width() - 2 * self.MARGIN)
        return fm.boundingRect(0, 0, width, 10000, WRAP, "W" * total).height() + 8

    @staticmethod
    def _out_font():
        font = fonts.mono(17, bold=True)
        font.setLetterSpacing(QFont.AbsoluteSpacing, 3)
        return font

    def _update_height(self) -> None:
        if not self._data:
            self.setFixedHeight(120)
            return
        cw = self._cell()
        h = self.MARGIN + cw + 30 + self._data.n_rows * cw + 40 + self._output_height() + self.MARGIN
        self.setFixedHeight(int(h))

    def resizeEvent(self, event):
        self._update_height()
        super().resizeEvent(event)

    # --- dessin ---
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        data = self._data
        if not data:
            p.setPen(color("text_dim"))
            p.setFont(fonts.ui(13))
            p.drawText(self.rect(), Qt.AlignCenter, "La grille apparaîtra ici après le calcul.")
            return

        n, rows = data.n_cols, data.n_rows
        cw = self._cell()
        x0 = (self.width() - n * cw) / 2
        y_key = self.MARGIN
        y_badge = y_key + cw + 6
        y_grid = y_badge + 26
        pad_from = n - data.padding  # colonnes >= pad_from de la dernière ligne = remplissage

        visible: set[tuple[int, int]] = set()
        badges: set[int] = set()
        reads: dict[tuple[int, int], int] = {}
        out = ""
        current: Event | None = None
        for ev in self._events[: self._step]:
            kind, r, c = ev
            current = ev
            if kind == "cell":
                visible.add((r, c))
            elif kind == "badge":
                badges.add(c)
            else:
                reads[(r, c)] = len(reads)
                out += data.rows[r][c]
        total_reads = max(1, n * rows - 1)
        current_col = current[2] if current and current[0] in ("cell", "read") else -1

        letter_font = fonts.mono(int(cw * 0.42), bold=True)

        def rect(r: int, c: int) -> QRectF:
            return QRectF(x0 + c * cw + 2, y_grid + r * cw + 2, cw - 4, cw - 4)

        # Ligne du mot-clé + pastilles de rang
        for c, ch in enumerate(data.keyword):
            kr = QRectF(x0 + c * cw + 2, y_key, cw - 4, cw - 4)
            active = c == current_col
            p.setPen(QPen(color("cyan") if active else color("violet", 0.7), 1.5))
            p.setBrush(color("cyan", 0.15) if active else color("violet", 0.14))
            p.drawRoundedRect(kr, 7, 7)
            p.setFont(letter_font)
            p.setPen(color("text"))
            p.drawText(kr, Qt.AlignCenter, ch)
            d = min(22.0, cw - 8)
            br = QRectF(x0 + c * cw + cw / 2 - d / 2, y_badge, d, d)
            if c in badges:
                p.setPen(Qt.NoPen)
                p.setBrush(color("violet", 0.9))
                p.drawEllipse(br)
                p.setPen(color("text"))
                p.setFont(fonts.ui(int(d * 0.5), bold=True))
                p.drawText(br, Qt.AlignCenter, str(data.ranks[c]))
            else:
                p.setPen(QPen(color("border_hi"), 1, Qt.DotLine))
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(br)

        # Cellules de la grille
        for r in range(rows):
            for c in range(n):
                cr = rect(r, c)
                is_current = current is not None and current[0] != "badge" and (current[1], current[2]) == (r, c)
                if (r, c) in reads:
                    tint = blend("cyan", "violet", reads[(r, c)] / total_reads)
                    border, fill = QColor(tint), QColor(tint)
                    fill.setAlphaF(0.30)
                    p.setPen(QPen(border, 1.4))
                    p.setBrush(fill)
                    text_color = color("text")
                elif (r, c) in visible:
                    p.setPen(QPen(color("border_hi"), 1.2))
                    p.setBrush(color("surface_hi"))
                    is_pad = r == rows - 1 and c >= pad_from and data.padding
                    text_color = color("warning") if is_pad else color("text")
                else:
                    p.setPen(QPen(color("border_hi", 0.7), 1, Qt.DashLine))
                    p.setBrush(Qt.NoBrush)
                    text_color = color("text_dim")
                if is_current:
                    glow = cr.adjusted(-3, -3, 3, 3)
                    p.setPen(QPen(color("cyan", 0.35), 3))
                    p.setBrush(Qt.NoBrush)
                    p.drawRoundedRect(glow, 9, 9)
                    p.setPen(QPen(color("cyan"), 2))
                    p.setBrush(color("cyan", 0.25))
                p.drawRoundedRect(cr, 7, 7)
                if (r, c) in visible or (r, c) in reads:
                    p.setFont(letter_font)
                    p.setPen(text_color)
                    p.drawText(cr, Qt.AlignCenter, data.rows[r][c])

        # Flux de sortie
        y_out = y_grid + rows * cw + 14
        p.setFont(fonts.ui(10, bold=True))
        p.setPen(color("text_dim"))
        label = "TEXTE CHIFFRÉ" if self._mode == "encrypt" else "TEXTE DÉCHIFFRÉ"
        p.drawText(QRectF(self.MARGIN, y_out, 240, 16), Qt.AlignLeft | Qt.AlignVCenter, label)
        p.setFont(self._out_font())
        p.setPen(color("cyan"))
        p.drawText(QRectF(self.MARGIN, y_out + 22, self.width() - 2 * self.MARGIN, self._output_height()),
                   OUT_FLAGS, out)
