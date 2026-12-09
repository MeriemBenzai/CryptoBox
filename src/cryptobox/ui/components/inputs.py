from __future__ import annotations

from PySide6.QtGui import QTextOption
from PySide6.QtWidgets import QLineEdit, QPlainTextEdit


class UpperLineEdit(QLineEdit):
    """Champ monoligne qui met en majuscules pendant la saisie."""

    def __init__(self, placeholder: str = "", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.textEdited.connect(self._upper)

    def _upper(self, text: str) -> None:
        up = text.upper()
        if up != text:
            pos = self.cursorPosition()
            self.setText(up)
            self.setCursorPosition(pos)


class MessageEdit(QPlainTextEdit):
    """Zone de message multiligne, mise en majuscules automatique."""

    def __init__(self, placeholder: str = "", uppercase: bool = True, parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setLineWrapMode(QPlainTextEdit.WidgetWidth)
        self.setWordWrapMode(QTextOption.WrapAnywhere)
        self._busy = False
        if uppercase:
            self.textChanged.connect(self._upper)

    def _upper(self) -> None:
        if self._busy:
            return
        text = self.toPlainText()
        up = text.upper()
        if up != text:
            self._busy = True
            pos = self.textCursor().position()
            self.setPlainText(up)
            cursor = self.textCursor()
            cursor.setPosition(min(pos, len(up)))
            self.setTextCursor(cursor)
            self._busy = False
