from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QScrollArea, QVBoxLayout, QWidget


def section(text: str) -> QLabel:
    """Petit titre de section en majuscules."""
    return QLabel(text.upper(), objectName="SectionTitle")


def field_label(text: str) -> QLabel:
    return QLabel(text, objectName="FieldLabel")


def scroll_body(page: QWidget, margins: tuple[int, int, int, int], spacing: int) -> QVBoxLayout:
    """Installe une zone défilante verticale dans `page` et retourne le layout de son contenu."""
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    scroll = QScrollArea(widgetResizable=True)
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    outer.addWidget(scroll)
    body = QWidget()
    scroll.setWidget(body)
    lay = QVBoxLayout(body)
    lay.setContentsMargins(*margins)
    lay.setSpacing(spacing)
    return lay


def set_prop(widget: QWidget, name: str, value) -> None:
    """Change une propriété dynamique et force la réévaluation du QSS."""
    widget.setProperty(name, value)
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()
