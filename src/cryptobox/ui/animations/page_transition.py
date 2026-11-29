from __future__ import annotations

from PySide6.QtWidgets import QStackedWidget

from .effects import fade_in


class AnimatedStack(QStackedWidget):
    """QStackedWidget avec transition fondu + glissement entre pages."""

    def set_current(self, index: int) -> None:
        if index == self.currentIndex():
            return
        self.setCurrentIndex(index)
        fade_in(self.currentWidget(), duration=300, offset=16)
