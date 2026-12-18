from __future__ import annotations

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QSpinBox,
                               QVBoxLayout)

from core import webhook
from core.config import Settings
from core.i18n import Translator, tr
from core.models import ScanResult
from .widgets import QPushButton


class _TestBridge(QObject):
    result = Signal(bool, str)


class SettingsDialog(QDialog):
    message = Signal(str)          # toast for the main window ("!" = warning)

    def __init__(self, parent, settings: Settings) -> None:
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle(tr("settings.title"))
        self.setMinimumWidth(520)
        self._bridge = _TestBridge()
        self._bridge.result.connect(self._test_done)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(10)
        t = QLabel(tr("settings.webhook"))
        t.setObjectName("section")
        lay.addWidget(t)
        self.enable = QCheckBox(tr("settings.webhook_enable"))
        self.enable.setChecked(bool(settings.get("webhook_enabled", True)))
        lay.addWidget(self.enable)

        form = QFormLayout()
        self.url = QLineEdit(str(settings.get("webhook_url", "") or ""))
        self.url.setEchoMode(QLineEdit.EchoMode.Password)      # the secret is never shown in clear text
        self.url.setPlaceholderText(tr("settings.webhook_url_ph"))
        self.lang = QComboBox()
        self.lang.addItem("Русский", "ru")
        self.lang.addItem("English", "en")
        self.lang.setCurrentIndex(max(self.lang.findData(settings.get("webhook_lang", "ru")), 0))
        self.days = QSpinBox()
        self.days.setRange(1, 90)
        self.days.setValue(int(settings.get("recent_days", 14)))
        form.addRow(tr("settings.webhook_url"), self.url)
        form.addRow(tr("settings.log_lang"), self.lang)
        form.addRow(tr("settings.recent_days"), self.days)
        lay.addLayout(form)

        self.src = QLabel()
        self.src.setObjectName("muted")
        self.src.setWordWrap(True)
        lay.addWidget(self.src)
        what = QLabel(tr("settings.what_sent"))
        what.setObjectName("muted")
        what.setWordWrap(True)
        lay.addWidget(what)
        self.err = QLabel("")
        self.err.setStyleSheet("color:#FF4D4D;")
        lay.addWidget(self.err)

        row = QHBoxLayout()
        self.b_test = QPushButton(tr("settings.test"))
        self.b_save = QPushButton(tr("btn.save"))
        self.b_save.setObjectName("primary")
        b_cancel = QPushButton(tr("btn.cancel"))
        row.addWidget(self.b_test)
        row.addStretch(1)
        row.addWidget(b_cancel)
        row.addWidget(self.b_save)
        lay.addLayout(row)

        self.url.textChanged.connect(lambda _: self._refresh_src())
        self.b_test.clicked.connect(self._test)
        self.b_save.clicked.connect(self._save)
        b_cancel.clicked.connect(self.reject)
        self._refresh_src()

    def _effective_url(self) -> tuple[str, str]:
        typed = self.url.text().strip()
        if typed:
            return typed, "settings"
        saved = self.settings.data.get("webhook_url")
        self.settings.data["webhook_url"] = ""            # resolve fallbacks without the saved override
        try:
            return webhook.url_source(self.settings)
        finally:
            self.settings.data["webhook_url"] = saved

    def _refresh_src(self) -> None:
        url, src = self._effective_url()
        self.src.setText(tr("settings.webhook_source", src=tr(f"settings.src.{src}"), url=webhook.mask(url)))

    def _test(self) -> None:
        url, _ = self._effective_url()
        if not webhook.is_valid_url(url):
            self.err.setText(tr("settings.test_no_url"))
            return
        self.err.setText("")
        self.b_test.setEnabled(False)
        tr_w = Translator(self.lang.currentData())
        embed = {"title": tr_w.t("webhook.test_title"), "description": tr_w.t("webhook.test_text"),
                 "color": 0x39FF14, "footer": {"text": "kotmir.tech"}}
        webhook.send_async(url, embed, lambda ok, msg: self._bridge.result.emit(ok, msg))

    def _test_done(self, ok: bool, msg: str) -> None:
        self.b_test.setEnabled(True)
        if ok:
            self.err.setText("")
            self.message.emit(tr("settings.test_ok"))
        else:
            self.err.setText(tr("settings.test_fail", err=msg))

    def _save(self) -> None:
        typed = self.url.text().strip()
        if typed and not webhook.is_valid_url(typed):
            self.err.setText(tr("settings.invalid_url"))
            return
        s = self.settings
        s["webhook_enabled"] = self.enable.isChecked()
        s["webhook_url"] = typed
        s["webhook_lang"] = self.lang.currentData()
        s["recent_days"] = self.days.value()
        s["webhook_notice_ack"] = True
        self.message.emit(tr("settings.saved"))
        self.accept()
