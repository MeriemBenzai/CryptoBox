"""Page d'outil générique : deux colonnes (entrée / résultat) + pied optionnel.

Les pages concrètes surchargent uniquement les hooks `build_*`, `read_key`,
`on_result`, `on_clear`, `on_mode_changed`.
"""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
                               QVBoxLayout, QWidget)

from ...core.ciphers.base import Cipher
from ...core.errors import CryptoBoxError, InvalidKeyError, InvalidMessageError
from ...core.models import CipherResult
from ...core.validation import clean_text, find_invalid_char
from ..animations.typewriter import Typewriter
from ..components.buttons import GlowButton
from ..components.card import Card
from ..components.inputs import MessageEdit
from ..components.segmented import SegmentedToggle
from ..components.status_badge import StatusBadge
from ..components.steps_view import StepsView
from ..utils import field_label, scroll_body, section, set_prop

DEFAULT_MODES = [("encrypt", "Chiffrer"), ("decrypt", "Déchiffrer")]
NARROW = 900


class BasePage(QWidget):
    notify = Signal(str, str)  # (message, type : ok | error | warn | info)
    message_label = "Message (lettres A–Z, sans espaces)"
    message_placeholder = "Ex. BONJOUR"
    uppercase = True

    def __init__(self, cipher: Cipher, modes=None, parent=None):
        super().__init__(parent)
        self.cipher = cipher
        self.key_widgets: list[QWidget] = []
        self._modes = modes or DEFAULT_MODES
        self.key_edit: QLineEdit | None = None  # champ de clé principal (créé par build_inputs)

        lay = scroll_body(self, (32, 28, 32, 28), 20)

        lay.addWidget(QLabel(cipher.name, objectName="PageTitle"))
        sub = QLabel(cipher.description, objectName="PageSubtitle", wordWrap=True)
        lay.addWidget(sub)

        self.columns = QBoxLayout(QBoxLayout.LeftToRight)
        self.columns.setSpacing(20)
        self.input_card, self.result_card = Card(), Card()
        self.columns.addWidget(self.input_card, 1, Qt.AlignTop)
        self.columns.addWidget(self.result_card, 1, Qt.AlignTop)
        lay.addLayout(self.columns)

        self.footer_card = Card()
        self.footer_lay = QVBoxLayout(self.footer_card)
        self.footer_lay.setContentsMargins(20, 18, 20, 18)
        self.footer_lay.setSpacing(12)
        self.footer_card.hide()
        lay.addWidget(self.footer_card)
        lay.addStretch(1)

        self._typewriter = Typewriter(lambda t: self.result_box.setPlainText(t), self)
        self._build_input_card()
        self._build_result_card()
        QShortcut(QKeySequence("Ctrl+Return"), self, activated=self.run)
        self.on_mode_changed(self.toggle.mode())

    # ---------- construction ----------
    def _build_input_card(self) -> None:
        lay = QVBoxLayout(self.input_card)
        lay.setContentsMargins(20, 18, 20, 20)
        lay.setSpacing(12)
        lay.addWidget(section("Entrée"))
        self.toggle = SegmentedToggle(self._modes)
        self.toggle.changed.connect(self._mode_changed)
        lay.addWidget(self.toggle)

        head = QHBoxLayout()
        self.message_title = field_label(self.message_label)
        head.addWidget(self.message_title)
        head.addStretch(1)
        self.counter = QLabel("0 lettre", objectName="Counter")
        self.clean_btn = GlowButton("Nettoyer", "small")
        self.clean_btn.setToolTip("Majuscules, sans accents ni espaces")
        self.clean_btn.clicked.connect(self._clean_message)
        head.addWidget(self.counter)
        head.addSpacing(8)
        head.addWidget(self.clean_btn)
        lay.addLayout(head)
        self.message_edit = MessageEdit(self.message_placeholder, self.uppercase)
        self.message_edit.setMinimumHeight(110)
        self.message_edit.setMaximumHeight(170)
        self.message_edit.textChanged.connect(self._message_changed)
        lay.addWidget(self.message_edit)

        self.key_form = QVBoxLayout()
        self.key_form.setSpacing(8)
        lay.addLayout(self.key_form)
        self.build_inputs(self.key_form)

        buttons = QHBoxLayout()
        self.run_btn = GlowButton("Lancer", "primary")
        self.run_btn.setToolTip("Ctrl + Entrée")
        self.run_btn.clicked.connect(self.run)
        self.clear_btn = GlowButton("Effacer", "ghost")
        self.clear_btn.clicked.connect(self.clear)
        buttons.addWidget(self.run_btn)
        buttons.addWidget(self.clear_btn)
        buttons.addStretch(1)
        lay.addSpacing(4)
        lay.addLayout(buttons)
        self.badge = StatusBadge()
        self.feedback = QLabel("", objectName="Feedback", wordWrap=True)
        self.feedback.hide()
        lay.addWidget(self.badge, 0, Qt.AlignLeft)
        lay.addWidget(self.feedback)

    def _build_result_card(self) -> None:
        lay = QVBoxLayout(self.result_card)
        lay.setContentsMargins(20, 18, 20, 20)
        lay.setSpacing(12)
        head = QHBoxLayout()
        head.addWidget(section("Résultat"))
        head.addStretch(1)
        self.copy_btn = GlowButton("Copier", "small")
        self.copy_btn.clicked.connect(self.copy_result)
        head.addWidget(self.copy_btn)
        lay.addLayout(head)
        self.result_box = QPlainTextEdit(objectName="ResultBox", readOnly=True)
        self.result_box.setPlaceholderText("Le résultat s'affichera ici.")
        self.result_box.setMinimumHeight(110)
        self.result_box.setMaximumHeight(170)
        lay.addWidget(self.result_box)
        self.extras = QVBoxLayout()
        lay.addLayout(self.extras)
        self.build_extras(self.extras)
        self.steps_title = section("Étapes")
        self.steps_title.hide()
        lay.addWidget(self.steps_title)
        self.steps = StepsView()
        lay.addWidget(self.steps)

    def add_footer(self, title: str, widget: QWidget, controls: QHBoxLayout | None = None) -> None:
        head = QHBoxLayout()
        head.addWidget(section(title))
        head.addStretch(1)
        if controls:
            head.addLayout(controls)
        self.footer_lay.addLayout(head)
        self.footer_lay.addWidget(widget)
        self.footer_card.show()

    # ---------- hooks à surcharger ----------
    def build_inputs(self, layout: QVBoxLayout) -> None: ...
    def build_extras(self, layout: QVBoxLayout) -> None: ...
    def read_key(self) -> str: return self.key_edit.text() if self.key_edit else ""
    def on_result(self, result: CipherResult, mode: str) -> None: ...
    def on_clear(self) -> None: ...
    def on_mode_changed(self, mode: str) -> None: ...
    def on_message_changed(self) -> None: ...
    def success_text(self, result: CipherResult, mode: str) -> str: return "Résultat calculé"
    def invalid_char(self, text: str) -> tuple[int, str] | None: return find_invalid_char(text)
    def clean(self, text: str) -> str: return clean_text(text)

    def execute(self, mode: str, message: str) -> CipherResult:
        key = self.read_key()
        return self.cipher.encrypt(message, key) if mode == "encrypt" else self.cipher.decrypt(message, key)

    # ---------- comportement ----------
    def _mode_changed(self, mode: str) -> None:
        self.on_mode_changed(mode)
        self._set_status("idle", "Prêt")

    def _message_changed(self) -> None:
        text = self.message_edit.toPlainText()
        bad = self.invalid_char(text)
        set_prop(self.message_edit, "invalid", bool(bad))
        n = len(text)
        if bad:
            self.counter.setText(f"caractère invalide en position {bad[0] + 1}")
        else:
            self.counter.setText(f"{n} lettre{'s' if n > 1 else ''}")
        set_prop(self.counter, "kind", "error" if bad else "")
        self.on_message_changed()

    def _clean_message(self) -> None:
        self.message_edit.setPlainText(self.clean(self.message_edit.toPlainText()))

    def _set_status(self, kind: str, text: str, detail: str = "") -> None:
        self.badge.set_status(kind, text)
        self.feedback.setText(detail)
        self.feedback.setVisible(bool(detail))

    def run(self) -> None:
        for w in [self.message_edit, *self.key_widgets]:
            set_prop(w, "invalid", False)
        mode = self.toggle.mode()
        try:
            result = self.execute(mode, self.message_edit.toPlainText())
        except InvalidMessageError as exc:
            self._fail(str(exc), [self.message_edit])
        except InvalidKeyError as exc:
            self._fail(str(exc), self.key_widgets)
        except CryptoBoxError as exc:
            self._fail(str(exc), [])
        else:
            self._typewriter.start(result.text)
            self.steps.set_steps(result.steps)
            self.steps_title.setVisible(bool(result.steps))
            self._set_status("ok", self.success_text(result, mode))
            self.on_result(result, mode)

    def _fail(self, message: str, widgets) -> None:
        for w in widgets:
            set_prop(w, "invalid", True)
        self._set_status("error", "Entrée invalide", message)
        self.notify.emit(message, "error")

    def clear(self) -> None:
        self._typewriter.start("")
        self.message_edit.clear()
        self.result_box.clear()
        self.steps.clear()
        self.steps_title.hide()
        for w in self.key_widgets:
            set_prop(w, "invalid", False)
        self._set_status("idle", "Prêt")
        self.on_clear()

    def copy_text(self, text: str) -> None:
        if not text:
            self.notify.emit("Rien à copier pour l'instant.", "warn")
            return
        QApplication.clipboard().setText(text)
        self.notify.emit("Copié dans le presse-papiers", "ok")

    def copy_result(self) -> None:
        self.copy_text(self.result_box.toPlainText())
        self.copy_btn.setText("Copié ✓")
        QTimer.singleShot(1400, lambda: self.copy_btn.setText("Copier"))

    def resizeEvent(self, event):
        direction = QBoxLayout.TopToBottom if self.width() < NARROW else QBoxLayout.LeftToRight
        if self.columns.direction() != direction:
            self.columns.setDirection(direction)
        super().resizeEvent(event)
