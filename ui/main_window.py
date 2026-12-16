from __future__ import annotations

import time

from PySide6.QtCore import QObject, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QDialog, QFileDialog, QFrame, QHBoxLayout, QLabel,
                               QMainWindow, QProgressBar, QPushButton, QTabWidget, QVBoxLayout, QWidget)

from core import reports
from core.config import APP_NAME, AUTHOR_URL, VERSION, Settings
from core.engine import PROFILES, ScanEngine
from core.i18n import i18n, tr
from core.models import ScanResult
from . import theme
from .tabs.accounts import AccountsTab
from .tabs.custom import CustomTab
from .tabs.logs import FileLogsTab
from .tabs.overview import OverviewTab
from .tabs.utilities import UtilitiesTab
from .tabs.yara_tab import YaraTab
from .worker import ScanWorker


class _LangBridge(QObject):
    """Core i18n is Qt-free; this bridges its listener into a Qt signal (safe across threads)."""
    changed = Signal(str)


def author_link_html() -> str:
    return f'<a href="{AUTHOR_URL}" style="color:{theme.LIME};text-decoration:none;">{tr("author.label")}</a>'


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumWidth(460)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 20, 22, 20)
        lay.setSpacing(10)
        self.title = QLabel(APP_NAME)
        self.title.setObjectName("title")
        self.ver = QLabel()
        self.ver.setObjectName("muted")
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.author = QLabel()
        self.author.setTextFormat(Qt.TextFormat.RichText)
        self.author.setOpenExternalLinks(True)
        self.author.setStyleSheet("font-size:15px; font-weight:700;")
        self.site = QLabel(f'<a href="{AUTHOR_URL}" style="color:{theme.LIME2};">{AUTHOR_URL}</a>')
        self.site.setOpenExternalLinks(True)
        self.site.setObjectName("mono")
        self.close_btn = QPushButton()
        self.close_btn.clicked.connect(self.accept)
        for w in (self.title, self.ver, self.text, self.author, self.site):
            lay.addWidget(w)
        lay.addWidget(self.close_btn, alignment=Qt.AlignmentFlag.AlignRight)
        self.retranslate()

    def retranslate(self) -> None:
        self.setWindowTitle(tr("about.title"))
        self.ver.setText(tr("about.version", v=VERSION))
        self.text.setText(tr("about.text"))
        self.author.setText(author_link_html())
        self.close_btn.setText(tr("btn.close"))


class MainWindow(QMainWindow):
    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        i18n.set_language(settings.get("language", "ru"))
        self.engine = ScanEngine(settings)
        self.worker: ScanWorker | None = None
        self.result: ScanResult | None = None
        self.last_step = ""
        self.resize(1180, 820)

        self._bridge = _LangBridge()
        self._bridge.changed.connect(self._on_language)
        i18n.subscribe(self._bridge.changed.emit)

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(16, 14, 16, 10)
        lay.setSpacing(10)

        # ---------------- header
        header = QFrame()
        header.setObjectName("header")
        h = QHBoxLayout(header)
        h.setContentsMargins(16, 10, 16, 10)
        h.setSpacing(10)
        tb = QVBoxLayout()
        tb.setSpacing(0)
        self.title = QLabel(APP_NAME)
        self.title.setObjectName("title")
        theme.glow(self.title, theme.LIME, 18)
        self.subtitle = QLabel()
        self.subtitle.setObjectName("subtitle")
        tb.addWidget(self.title)
        tb.addWidget(self.subtitle)
        h.addLayout(tb)
        h.addStretch(1)
        self.profile_lbl = QLabel()
        self.profile_lbl.setObjectName("muted")
        self.profile = QComboBox()
        self.b_dir = QPushButton()
        self.b_scan = QPushButton()
        self.b_scan.setObjectName("primary")
        theme.glow(self.b_scan, theme.LIME, 20)
        self.b_stop = QPushButton()
        self.b_stop.setObjectName("danger")
        self.b_stop.setVisible(False)
        for w in (self.profile_lbl, self.profile, self.b_dir, self.b_scan, self.b_stop):
            h.addWidget(w)
        h.addSpacing(12)
        self.b_ru, self.b_en = QPushButton("RU"), QPushButton("EN")
        grp = QButtonGroup(self)
        grp.setExclusive(True)
        for b, code in ((self.b_ru, "ru"), (self.b_en, "en")):
            b.setObjectName("lang")
            b.setCheckable(True)
            b.setChecked(i18n.lang == code)
            grp.addButton(b)
            b.clicked.connect(lambda _=False, c=code: i18n.set_language(c))
            h.addWidget(b)
        self.b_about = QPushButton()
        h.addWidget(self.b_about)
        lay.addWidget(header)

        # ---------------- progress
        prow = QHBoxLayout()
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(14)
        theme.glow(self.progress, theme.LIME, 14)
        self.status = QLabel()
        self.status.setObjectName("muted")
        prow.addWidget(self.progress, 1)
        prow.addWidget(self.status)
        lay.addLayout(prow)

        # ---------------- tabs
        self.tabs = QTabWidget()
        self.overview = OverviewTab()
        self.logs = FileLogsTab()
        self.accounts = AccountsTab()
        self.utils = UtilitiesTab(self.engine)
        self.yara = YaraTab(settings)
        self.custom = CustomTab(settings)
        for w in (self.overview, self.logs, self.accounts, self.utils, self.yara, self.custom):
            self.tabs.addTab(w, "")
        theme.glow(self.tabs.tabBar(), theme.LIME, 16)
        lay.addWidget(self.tabs, 1)

        # ---------------- footer
        foot = QHBoxLayout()
        self.author = QLabel()
        self.author.setTextFormat(Qt.TextFormat.RichText)
        self.author.setOpenExternalLinks(True)   # opens https://kotmir.tech/ in the default browser
        self.author.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.author.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ver = QLabel(f"v{VERSION}")
        self.ver.setObjectName("muted")
        foot.addWidget(self.author)
        foot.addStretch(1)
        foot.addWidget(self.ver)
        lay.addLayout(foot)

        # ---------------- wiring
        self.b_scan.clicked.connect(self.start_scan)
        self.b_stop.clicked.connect(self.stop_scan)
        self.b_about.clicked.connect(self.show_about)
        self.b_dir.clicked.connect(self.choose_dir)
        self.profile.currentIndexChanged.connect(self._profile_changed)
        self.overview.export_requested.connect(self.export_report)
        for t in (self.overview, self.utils, self.custom):
            t.message.connect(self.flash)
        self.custom.changed.connect(self.yara.reload)

        self._fill_profiles(settings.get("profile", "quick"))
        self.retranslate()
        self.overview.set_result(None)

    # ---------------- language
    def _on_language(self, lang: str) -> None:
        self.settings["language"] = lang
        self.b_ru.setChecked(lang == "ru")
        self.b_en.setChecked(lang == "en")
        self.retranslate()

    def retranslate(self) -> None:
        self.setWindowTitle(f"{APP_NAME} — {tr('app.subtitle')}")
        self.subtitle.setText(tr("app.subtitle"))
        self.profile_lbl.setText(tr("profile.label"))
        self.b_dir.setText(tr("btn.choose_dir"))
        self.b_about.setText(tr("btn.about"))
        self.b_stop.setText(tr("btn.stop"))
        self._set_scan_text()
        self.author.setText(author_link_html())
        for i, k in enumerate(("overview", "logs", "accounts", "utilities", "yara", "custom")):
            self.tabs.setTabText(i, tr(f"tab.{k}"))
        cur = self.profile.currentData()
        self._fill_profiles(cur or self.settings.get("profile", "quick"))
        for t in (self.overview, self.logs, self.accounts, self.utils, self.yara, self.custom):
            t.retranslate()
        if self.worker and self.worker.isRunning():
            self.status.setText(tr("status.scanning"))
        elif self.result is None:
            self.status.setText(tr("status.idle"))

    def _set_scan_text(self) -> None:
        self.b_scan.setText(tr("btn.scan"))

    def _fill_profiles(self, current: str) -> None:
        self.profile.blockSignals(True)
        self.profile.clear()
        for p in PROFILES:
            self.profile.addItem(tr(f"profile.{p}"), p)
        self.profile.setCurrentIndex(max(self.profile.findData(current), 0))
        self.profile.blockSignals(False)
        self.b_dir.setVisible(True)

    def _profile_changed(self) -> None:
        self.settings["profile"] = self.profile.currentData()

    def choose_dir(self) -> None:
        d = QFileDialog.getExistingDirectory(self, tr("dlg.choose_dir"), self.settings.get("custom_dir", ""))
        if d:
            self.settings["custom_dir"] = d
            self.settings["profile"] = "custom"
            self.profile.setCurrentIndex(self.profile.findData("custom"))
            self.flash(d)

    # ---------------- scanning
    def start_scan(self) -> None:
        if self.worker and self.worker.isRunning():
            return
        profile = self.profile.currentData() or "quick"
        if profile == "custom" and not self.settings.get("custom_dir"):
            self.choose_dir()
            if not self.settings.get("custom_dir"):
                return
        self.b_scan.setEnabled(False)
        self.b_stop.setVisible(True)
        self.progress.setValue(0)
        self.status.setText(tr("status.scanning"))
        self._t0 = time.time()
        self.worker = ScanWorker(self.engine, profile)
        self.worker.progress.connect(self._on_progress)
        self.worker.done.connect(self._on_done)
        self.worker.failed.connect(lambda e: self.flash(tr("msg.error", err=e)))
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def stop_scan(self) -> None:
        if self.worker:
            self.worker.cancel()

    def _on_progress(self, pct: int, text: str) -> None:
        self.progress.setValue(pct)
        key = f"status.step.{text}"
        label = tr(key) if text in ("minecraft", "archives", "browsers", "processes", "events", "accounts", "done") else text
        self.status.setText(f"{tr('status.scanning')}  {label}")

    def _on_done(self, res: ScanResult) -> None:
        self.result = res
        for t in (self.overview, self.logs, self.accounts, self.utils):
            t.set_result(res)
        cancelled = any("cancelled" in e for e in res.errors)
        self.status.setText(tr("status.cancelled") if cancelled
                            else tr("status.done", sec=f"{time.time() - self._t0:.1f}"))
        self.progress.setValue(100)
        self.tabs.setCurrentWidget(self.overview)

    def _on_finished(self) -> None:
        self.b_scan.setEnabled(True)
        self.b_stop.setVisible(False)

    # ---------------- misc
    def export_report(self) -> None:
        if not self.result:
            self.flash(tr("msg.nothing"))
            return
        path, _ = QFileDialog.getSaveFileName(self, tr("dlg.export_title"), "kotmir_report.html", tr("dlg.export_filter"))
        if not path:
            return
        try:
            out = reports.export(self.result, i18n, path)
            self.flash(tr("msg.exported", path=out))
        except OSError as e:
            self.flash(tr("msg.error", err=str(e)))

    def show_about(self) -> None:
        dlg = AboutDialog(self)
        i18n.subscribe(lambda _l, d=dlg: d.retranslate() if d.isVisible() else None)
        dlg.exec()

    def flash(self, text: str) -> None:
        self.status.setText(text)

    def closeEvent(self, ev) -> None:  # noqa: N802
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(3000)
        super().closeEvent(ev)
