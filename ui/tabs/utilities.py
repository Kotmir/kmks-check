from __future__ import annotations

from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QHBoxLayout, QHeaderView, QLabel, QPushButton,
                               QTabWidget, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget)
from PySide6.QtCore import Signal

from core.engine import ScanEngine
from core.i18n import i18n, tr
from core.models import ScanResult
from .. import theme
from ..worker import ScanWorker


def _table(cols: int) -> QTableWidget:
    t = QTableWidget(0, cols)
    t.setAlternatingRowColors(True)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
    t.horizontalHeader().setStretchLastSection(True)
    return t


class UtilitiesTab(QWidget):
    message = Signal(str)

    def __init__(self, engine: ScanEngine) -> None:
        super().__init__()
        self.engine = engine
        self.result: ScanResult | None = None
        self.worker: ScanWorker | None = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)

        bar = QHBoxLayout()
        self.b_proc, self.b_br = QPushButton(), QPushButton()
        self.only_flagged = QCheckBox()
        bar.addWidget(self.b_proc)
        bar.addWidget(self.b_br)
        bar.addWidget(self.only_flagged)
        bar.addStretch(1)
        lay.addLayout(bar)

        self.sub = QTabWidget()
        self.t_proc, self.t_ext, self.t_dl, self.t_sys = _table(4), _table(5), _table(4), _table(3)
        for w in (self.t_proc, self.t_ext, self.t_dl, self.t_sys):
            self.sub.addTab(w, "")
        lay.addWidget(self.sub, 3)

        self.err_title = QLabel()
        self.err_title.setObjectName("section")
        self.errors = QTextEdit()
        self.errors.setReadOnly(True)
        lay.addWidget(self.err_title)
        lay.addWidget(self.errors, 1)

        self.b_proc.clicked.connect(lambda: self._run(("processes",)))
        self.b_br.clicked.connect(lambda: self._run(("browsers",)))
        self.only_flagged.toggled.connect(lambda _: self.refresh())
        self.retranslate()

    def _run(self, only: tuple[str, ...]) -> None:
        if self.worker and self.worker.isRunning():
            return
        self.b_proc.setEnabled(False)
        self.b_br.setEnabled(False)
        self.worker = ScanWorker(self.engine, "quick", only=only, save_history=False)
        self.worker.done.connect(self._partial_done)
        self.worker.failed.connect(lambda e: self.message.emit(tr("msg.error", err=e)))
        self.worker.finished.connect(lambda: (self.b_proc.setEnabled(True), self.b_br.setEnabled(True)))
        self.worker.start()

    def _partial_done(self, res: ScanResult) -> None:
        if self.result is None:
            self.result = res
        else:  # merge the partial result into what we show
            r = self.result
            if res.processes:
                r.processes, r.syschecks = res.processes, res.syschecks
            if res.extensions or res.downloads:
                r.extensions, r.downloads = res.extensions, res.downloads
            r.errors = list(dict.fromkeys(r.errors + res.errors))
        self.refresh()

    def set_result(self, res: ScanResult | None) -> None:
        self.result = res
        self.refresh()

    def refresh(self) -> None:
        r = self.result
        flagged = self.only_flagged.isChecked()
        procs = [p for p in (r.processes if r else []) if p.risk or not flagged]
        self.t_proc.setRowCount(len(procs))
        for i, p in enumerate(procs):
            for j, v in enumerate((str(p.pid), p.name, p.cmdline, p.risk)):
                it = QTableWidgetItem(v)
                if j == 3 and p.risk:
                    it.setForeground(QColor(theme.RISK_COLORS.get(p.risk, theme.TEXT)))
                self.t_proc.setItem(i, j, it)
        exts = r.extensions if r else []
        self.t_ext.setRowCount(len(exts))
        for i, e in enumerate(exts):
            for j, v in enumerate((e.browser, e.profile, e.name, e.version, e.ext_id)):
                self.t_ext.setItem(i, j, QTableWidgetItem(v))
        dls = r.downloads if r else []
        self.t_dl.setRowCount(len(dls))
        for i, d in enumerate(dls):
            for j, v in enumerate((d.browser, d.path, d.url, i18n.format_dt(d.ts))):
                self.t_dl.setItem(i, j, QTableWidgetItem(v))
        sysc = r.syschecks if r else []
        self.t_sys.setRowCount(len(sysc))
        for i, s in enumerate(sysc):
            self.t_sys.setItem(i, 0, QTableWidgetItem(tr(f"sys.{s.key}") if s.key not in ("autostart",) else tr("sys.autostart")))
            st = QTableWidgetItem(tr(f"status.{s.status}"))
            st.setForeground(QColor(theme.STATUS_COLORS.get(s.status, theme.TEXT)))
            self.t_sys.setItem(i, 1, st)
            self.t_sys.setItem(i, 2, QTableWidgetItem(s.value))
        self.errors.setPlainText("\n".join(r.errors) if r else "")

    def retranslate(self) -> None:
        self.b_proc.setText(tr("util.btn.processes"))
        self.b_br.setText(tr("util.btn.browsers"))
        self.only_flagged.setText(tr("util.only_flagged"))
        for i, k in enumerate(("util.processes", "util.extensions", "util.downloads", "util.system")):
            self.sub.setTabText(i, tr(k))
        self.err_title.setText(tr("util.errors"))
        self.t_proc.setHorizontalHeaderLabels([tr("util.col.pid"), tr("util.col.name"), tr("util.col.cmdline"), tr("util.col.risk")])
        self.t_ext.setHorizontalHeaderLabels([tr("util.col.browser"), tr("util.col.profile"), tr("util.col.name"),
                                              tr("util.col.version"), tr("util.col.id")])
        self.t_dl.setHorizontalHeaderLabels([tr("util.col.browser"), tr("logs.col.path"), tr("util.col.url"), tr("logs.col.time")])
        self.t_sys.setHorizontalHeaderLabels([tr("util.col.check"), tr("util.col.status"), tr("util.col.value")])
        self.refresh()
