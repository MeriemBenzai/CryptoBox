from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from ..core.registry import Registry
from .animations.page_transition import AnimatedStack
from .components.sidebar import Sidebar
from .components.toast import Toast
from .pages import PAGES
from .pages.dashboard_page import DashboardPage

COLLAPSE_BELOW = 900


class MainWindow(QMainWindow):
    def __init__(self, registry: Registry):
        super().__init__()
        self.setWindowTitle("CryptoBox")
        self.resize(1200, 780)
        self.setMinimumSize(560, 520)

        root = QWidget(objectName="Root")
        self.setCentralWidget(root)
        row = QHBoxLayout(root)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)

        ciphers = [(c, PAGES[c.slug]) for c in registry.all() if c.slug in PAGES]
        self.sidebar = Sidebar(
            [("dashboard", "Dashboard", "◈")] + [(c.slug, c.name, icon) for c, (_, icon) in ciphers]
        )
        self.stack = AnimatedStack()
        row.addWidget(self.sidebar)
        row.addWidget(self.stack, 1)
        self.toast = Toast(root)

        self._index: dict[str, int] = {}
        dashboard = DashboardPage([(c, icon) for c, (_, icon) in ciphers])
        dashboard.open_tool.connect(self.go_to)
        self._add("dashboard", dashboard)
        for cipher, (page_cls, _) in ciphers:
            page = page_cls(cipher)
            page.notify.connect(self.toast.show_message)
            self._add(cipher.slug, page)

        self.sidebar.navigate.connect(self.go_to)
        self.sidebar.set_active("dashboard")

    def _add(self, slug: str, page: QWidget) -> None:
        self._index[slug] = self.stack.addWidget(page)

    def go_to(self, slug: str) -> None:
        self.sidebar.set_active(slug)
        self.stack.set_current(self._index[slug])

    def resizeEvent(self, event):
        self.sidebar.auto_collapse(self.width() < COLLAPSE_BELOW)
        super().resizeEvent(event)
