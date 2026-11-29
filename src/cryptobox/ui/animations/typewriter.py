from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QEasingCurve, QObject, QVariantAnimation


class Typewriter(QObject):
    """Fait apparaître un texte lettre par lettre via un callback."""

    def __init__(self, set_text: Callable[[str], None], parent: QObject | None = None):
        super().__init__(parent)
        self._set_text = set_text
        self._text = ""
        self._anim = QVariantAnimation(self)
        self._anim.setEasingCurve(QEasingCurve.OutQuad)
        self._anim.valueChanged.connect(lambda v: self._set_text(self._text[: int(v)]))
        self._anim.finished.connect(lambda: self._set_text(self._text))

    def start(self, text: str, ms_per_char: int = 22, max_ms: int = 1100) -> None:
        self._anim.stop()
        self._text = text
        if not text:
            self._set_text("")
            return
        self._anim.setStartValue(0)
        self._anim.setEndValue(len(text))
        self._anim.setDuration(max(200, min(max_ms, len(text) * ms_per_char)))
        self._anim.start()
