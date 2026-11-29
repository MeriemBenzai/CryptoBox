"""Animations réutilisables (Qt natif) : fondu et glissement."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QParallelAnimationGroup, QPoint, QPropertyAnimation, QTimer
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget


def fade_in(widget: QWidget, duration: int = 260, offset: int = 0, delay: int = 0) -> None:
    """Fondu d'entrée, avec léger glissement vertical si `offset` > 0."""
    token = getattr(widget, "_fx_token", 0) + 1
    widget._fx_token = token
    old = getattr(widget, "_fx_group", None)
    if old is not None:
        try:
            old.stop()
            old.deleteLater()
        except RuntimeError:
            pass
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)

    def start() -> None:
        try:
            _start()
        except RuntimeError:  # widget supprimé avant la fin du délai
            pass

    def _start() -> None:
        if getattr(widget, "_fx_token", 0) != token:
            return
        group = QParallelAnimationGroup(widget)
        fade = QPropertyAnimation(effect, b"opacity", group)
        fade.setDuration(duration)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        fade.setEasingCurve(QEasingCurve.OutCubic)
        if offset:
            end = widget.pos()
            slide = QPropertyAnimation(widget, b"pos", group)
            slide.setDuration(duration)
            slide.setStartValue(end + QPoint(0, offset))
            slide.setEndValue(end)
            slide.setEasingCurve(QEasingCurve.OutCubic)
        group.finished.connect(lambda: widget.setGraphicsEffect(None))
        widget._fx_group = group
        group.start()

    QTimer.singleShot(delay, start)
