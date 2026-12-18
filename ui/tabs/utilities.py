from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QTabWidget, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget)

from core.engine import ScanEngine
from core.i18n import i18n, tr
from core.models import ScanResult
from .. import theme
from ..widgets import QPushButton
from ..worker import ScanWorker

MODES = ("relevant", "apps", "system", "all")
RELEVANT = {"flagged", "java", "launcher", "userloc"}


def _table(cols: int) -> QTableWidget:
    t = QTableWidget(0, cols)
    t.setAlternatingRowColors(True)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
    t.horizontalHeader().setStretchLastSection(True)
    return t


def _page(table: QTableWidget, bar: QHBoxLayout) -> QWidget:
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(6, 8, 6, 6)
    lay.addLayout(bar)
    lay.addWidget(table, 1)
    return w


class UtilitiesTab(QWidget):
    message = Signal(str)          # "!text" = warning toast

    def __init__(self, settings) -> None:
        super().__init__()
        self.settings = settings
        self.result: ScanResult | None = None
        self.worker: ScanWorker | None = None
        # a private engine: a partial run must never reset the cancel flag of the main scan
        self.engine = ScanEngine(settings)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        top = QHBoxLayout()
        self.b_proc, self.b_br = QPushButton(), QPushButton()
        top.addWidget(self.b_proc)
        top.addWidget(self.b_br)
        top.addStretch(1)
        lay.addLayout(top)

        self.sub = QTabWidget()
        # processes
        self.t_proc = _table(5)
        self.mode_lbl = QLabel()
        self.mode_lbl.setObjectName("muted")
        self.mode = QComboBox()
        self.p_search = QLineEdit()
        self.p_count = QLabel()
        self.p_count.setObjectName("muted")
        pb = QHBoxLayout()
        for w in (self.mode_lbl, self.mode):
            pb.addWidget(w)
        pb.addWidget(self.p_search, 1)
        pb.addWidget(self.p_count)
        # extensions
        self.t_ext = _table(5)
        self.e_count = QLabel()
        self.e_count.setObjectName("muted")
        eb = QHBoxLayout()
        eb.addStretch(1)
        eb.addWidget(self.e_count)
        # downloads
        self.t_dl = _table(5)
        self.only_susp = QCheckBox()
        self.d_search = QLineEdit()
        self.d_count = QLabel()
        self.d_count.setObjectName("muted")
        db = QHBoxLayout()
        db.addWidget(self.only_susp)
        db.addWidget(self.d_search, 1)
        db.addWidget(self.d_count)
        # system
        self.t_sys = _table(3)
        sb = QHBoxLayout()
        sb.addStretch(1)

        for tbl, bar in ((self.t_proc, pb), (self.t_ext, eb), (self.t_dl, db), (self.t_sys, sb)):
            self.sub.addTab(_page(tbl, bar), "")
        lay.addWidget(self.sub, 3)

        self.err_title = QLabel()
        self.err_title.setObjectName("section")
        self.errors = QTextEdit()
        self.errors.setReadOnly(True)
        lay.addWidget(self.err_title)
        lay.addWidget(self.errors, 1)

        self.b_proc.clicked.connect(lambda: self._run(("processes",), "util.processes"))
        self.b_br.clicked.connect(lambda: self._run(("browsers",), "util.downloads"))
        self.mode.currentIndexChanged.connect(lambda _: self.refresh_processes())
        self.p_search.textChanged.connect(lambda _: self.refresh_processes())
        self.only_susp.toggled.connect(lambda _: self.refresh_downloads())
        self.d_search.textChanged.connect(lambda _: self.refresh_downloads())
        self._fill_modes()
        self.retranslate()

    # ---- partial scans -------------------------------------------------
    def _run(self, only: tuple[str, ...], label_key: str) -> None:
        if self.worker and self.worker.isRunning():
            self.message.emit("!" + tr("toast.running"))
            return
        self.b_proc.setEnabled(False)
        self.b_br.setEnabled(False)
        self.message.emit(tr("util.running"))
        self._what = tr(label_key)
        self.worker = ScanWorker(self.engine, "quick", only=only, save_history=False)
        self.worker.done.connect(self._partial_done)
        self.worker.failed.connect(lambda e: self.message.emit("!" + tr("msg.error", err=e)))
        self.worker.finished.connect(self._finished)
        self.worker.start()

    def _finished(self) -> None:
        self.b_proc.setEnabled(True)
        self.b_br.setEnabled(True)

    def _partial_done(self, res: ScanResult) -> None:
        if self.result is None:
            self.result = res
        else:
            r = self.result
            if res.processes:
                r.processes, r.syschecks = res.processes, res.syschecks
            if res.extensions or res.downloads:
                r.extensions, r.downloads = res.extensions, res.downloads
            r.errors = list(dict.fromkeys(r.errors + res.errors))
        self.refresh()
        self.message.emit(tr("util.refreshed", what=getattr(self, "_what", "")))

    def set_result(self, res: ScanResult | None) -> None:
        self.result = res
        self.refresh()

    # ---- views ---------------------------------------------------------
    def _fill_modes(self) -> None:
        cur = self.mode.currentData() or "relevant"
        self.mode.blockSignals(True)
        self.mode.clear()
        for m in MODES:
            self.mode.addItem(tr(f"util.mode.{m}"), m)
        self.mode.setCurrentIndex(max(self.mode.findData(cur), 0))
        self.mode.blockSignals(False)

    def refresh(self) -> None:
        self.refresh_processes()
        r = self.result
        exts = r.extensions if r else []
        self.t_ext.setRowCount(len(exts))
        for i, e in enumerate(exts):
            for j, v in enumerate((e.browser, e.profile, e.name, e.version, e.ext_id)):
                self.t_ext.setItem(i, j, QTableWidgetItem(v))
        self.e_count.setText(tr("util.shown", shown=len(exts), total=len(exts)))
        self.refresh_downloads()
        sysc = r.syschecks if r else []
        self.t_sys.setRowCount(len(sysc))
        for i, s in enumerate(sysc):
            key = "sys.autostart" if s.key == "autostart" else f"sys.{s.key}"
            self.t_sys.setItem(i, 0, QTableWidgetItem(tr(key)))
            st = QTableWidgetItem(tr(f"status.{s.status}"))
            st.setForeground(QColor(theme.STATUS_COLORS.get(s.status, theme.TEXT)))
            self.t_sys.setItem(i, 1, st)
            self.t_sys.setItem(i, 2, QTableWidgetItem(s.value))
        self.errors.setPlainText("\n".join(r.errors) if r else tr("util.nothing"))

    def refresh_processes(self) -> None:
        r = self.result
        allp = r.processes if r else []
        mode = self.mode.currentData() or "relevant"
        q = self.p_search.text().strip().lower()

        def keep(p) -> bool:
            if mode == "relevant" and p.category not in RELEVANT:
                return False
            if mode == "apps" and p.category == "system":
                return False
            if mode == "system" and p.category != "system":
                return False
            return not q or q in (p.name + " " + p.cmdline + " " + p.exe).lower()

        rows = sorted((p for p in allp if keep(p)), key=lambda p: (p.category != "flagged", p.name.lower()))
        self.t_proc.setUpdatesEnabled(False)
        self.t_proc.setRowCount(len(rows))
        for i, p in enumerate(rows):
            vals = (str(p.pid), p.name, tr(f"util.cat.{p.category}"), p.risk or "", p.cmdline or p.exe)
            for j, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if j == 3 and p.risk:
                    it.setForeground(QColor(theme.RISK_COLORS.get(p.risk, theme.TEXT)))
                if j == 4 and p.exe:
                    it.setToolTip(p.exe)
                self.t_proc.setItem(i, j, it)
        self.t_proc.setUpdatesEnabled(True)
        self.t_proc.setColumnWidth(0, 70)
        self.t_proc.setColumnWidth(1, 190)
        self.t_proc.setColumnWidth(2, 170)
        self.t_proc.setColumnWidth(3, 80)
        self.p_count.setText(tr("util.shown", shown=len(rows), total=len(allp)))

    def refresh_downloads(self) -> None:
        r = self.result
        allr = r.downloads if r else []
        q = self.d_search.text().strip().lower()
        only = self.only_susp.isChecked()
        rows = [d for d in allr if (not only or d.suspicious) and (not q or q in (d.path + " " + d.url).lower())]
        rows.sort(key=lambda d: (not d.suspicious, -(d.ts or 0)))
        self.t_dl.setRowCount(len(rows))
        for i, d in enumerate(rows):
            vals = (d.browser, d.path, d.url, d.risk or ("•" if d.suspicious else ""), i18n.format_dt(d.ts))
            for j, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if j == 3 and d.suspicious:
                    it.setForeground(QColor(theme.RISK_COLORS.get(d.risk or "LOW", theme.RISK_COLORS["LOW"])))
                self.t_dl.setItem(i, j, it)
        self.t_dl.setColumnWidth(0, 90)
        self.t_dl.setColumnWidth(1, 360)
        self.t_dl.setColumnWidth(2, 300)
        self.t_dl.setColumnWidth(3, 70)
        self.d_count.setText(tr("util.shown", shown=len(rows), total=len(allr)))

    def retranslate(self) -> None:
        self.b_proc.setText(tr("util.btn.processes"))
        self.b_br.setText(tr("util.btn.browsers"))
        self.mode_lbl.setText(tr("util.mode"))
        self.only_susp.setText(tr("util.only_susp"))
        self.p_search.setPlaceholderText(tr("util.search"))
        self.d_search.setPlaceholderText(tr("util.search"))
        self._fill_modes()
        for i, k in enumerate(("util.processes", "util.extensions", "util.downloads", "util.system")):
            self.sub.setTabText(i, tr(k))
        self.err_title.setText(tr("util.errors"))
        self.t_proc.setHorizontalHeaderLabels([tr("util.col.pid"), tr("util.col.name"), tr("util.col.category"),
                                               tr("util.col.risk"), tr("util.col.cmdline")])
        self.t_ext.setHorizontalHeaderLabels([tr("util.col.browser"), tr("util.col.profile"), tr("util.col.name"),
                                              tr("util.col.version"), tr("util.col.id")])
        self.t_dl.setHorizontalHeaderLabels([tr("util.col.browser"), tr("logs.col.path"), tr("util.col.url"),
                                             tr("util.col.risk"), tr("logs.col.time")])
        self.t_sys.setHorizontalHeaderLabels([tr("util.col.check"), tr("util.col.status"), tr("util.col.value")])
        self.refresh()
