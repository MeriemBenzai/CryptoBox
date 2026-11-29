from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from ..core.registry import default_registry
from .main_window import MainWindow
from .theme import build_stylesheet, fonts


def run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("CryptoBox")
    fonts.load_fonts()
    app.setStyleSheet(build_stylesheet())
    window = MainWindow(default_registry())
    window.show()
    return app.exec()
