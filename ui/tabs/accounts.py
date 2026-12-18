from __future__ import annotations

from PySide6.QtGui import QColor
<<<<<<< HEAD
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QFrame, QHBoxLayout, QHeaderView, QLabel, QMessageBox,
                               QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget)
from PySide6.QtCore import Signal

from core import history
from core.i18n import i18n, tr
from core.models import Account, AccountSource, ScanResult
from core.utils import open_folder
from .. import theme
from ..widgets import QPushButton
=======
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QHBoxLayout, QHeaderView, QLabel, QPushButton,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from core import history
from core.i18n import i18n, tr
from core.models import Account, ScanResult
from core.utils import open_folder
from .. import theme
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def _table(cols: int) -> QTableWidget:
    t = QTableWidget(0, cols)
    t.setAlternatingRowColors(True)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.verticalHeader().setVisible(False)
<<<<<<< HEAD
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
    t.horizontalHeader().setStretchLastSection(True)
=======
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    return t


class AccountsTab(QWidget):
<<<<<<< HEAD
    message = Signal(str)          # "!text" = warning toast
    history_changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.accounts: list[Account] = []
        self.sources: list[AccountSource] = []
        self.scanned = False

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(8)
=======
    def __init__(self) -> None:
        super().__init__()
        self.accounts: list[Account] = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

        self.t1 = QLabel()
        self.t1.setObjectName("section")
        lay.addWidget(self.t1)
        self.privacy = QLabel()
        self.privacy.setObjectName("muted")
        self.privacy.setWordWrap(True)
        lay.addWidget(self.privacy)
<<<<<<< HEAD

        self.table = _table(5)
        lay.addWidget(self.table, 3)

        # empty state (shown instead of an empty grid)
        self.empty = QFrame()
        self.empty.setObjectName("panel")
        el = QVBoxLayout(self.empty)
        self.empty_title = QLabel()
        self.empty_title.setObjectName("section")
        self.empty_hint = QLabel()
        self.empty_hint.setObjectName("muted")
        self.empty_hint.setWordWrap(True)
        el.addWidget(self.empty_title)
        el.addWidget(self.empty_hint)
        lay.addWidget(self.empty)

=======
        self.table = _table(5)
        lay.addWidget(self.table, 3)

>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        row = QHBoxLayout()
        self.b_uuid, self.b_nick, self.b_open = QPushButton(), QPushButton(), QPushButton()
        for b in (self.b_uuid, self.b_nick, self.b_open):
            row.addWidget(b)
        row.addStretch(1)
        lay.addLayout(row)

<<<<<<< HEAD
        self.t_src = QLabel()
        self.t_src.setObjectName("section")
        lay.addWidget(self.t_src)
        self.src_view = QTextEdit()
        self.src_view.setReadOnly(True)
        self.src_view.setMaximumHeight(120)
        lay.addWidget(self.src_view)

        self.t2 = QLabel()
        self.t2.setObjectName("section")
        lay.addWidget(self.t2)
        self.hist = _table(6)
        lay.addWidget(self.hist, 2)
        self.hist_empty = QLabel()
        self.hist_empty.setObjectName("muted")
        lay.addWidget(self.hist_empty)
        row2 = QHBoxLayout()
        self.b_clear = QPushButton()
        self.b_clear.setObjectName("danger")
        self.hist_path = QLabel()
        self.hist_path.setObjectName("path")
        row2.addWidget(self.b_clear)
        row2.addWidget(self.hist_path, 1)
        lay.addLayout(row2)

        self.b_uuid.clicked.connect(self._copy_uuid)
        self.b_nick.clicked.connect(self._copy_nick)
=======
        self.t2 = QLabel()
        self.t2.setObjectName("section")
        lay.addWidget(self.t2)
        self.hist = _table(5)
        lay.addWidget(self.hist, 2)
        row2 = QHBoxLayout()
        self.b_clear = QPushButton()
        row2.addWidget(self.b_clear)
        row2.addStretch(1)
        lay.addLayout(row2)

        self.b_uuid.clicked.connect(lambda: self._copy("uuid"))
        self.b_nick.clicked.connect(lambda: self._copy("name"))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.b_open.clicked.connect(self._open)
        self.b_clear.clicked.connect(self._clear_history)
        self.retranslate()

    def set_result(self, res: ScanResult | None) -> None:
        self.accounts = list(res.accounts) if res else []
<<<<<<< HEAD
        self.sources = list(res.account_sources) if res else []
        self.scanned = res is not None
        self.refresh()

    # ---- actions -------------------------------------------------------
    def _current(self) -> Account | None:
        r = self.table.currentRow()
        if 0 <= r < len(self.accounts):
            return self.accounts[r]
        self.message.emit("!" + tr("toast.select_first"))
        return None

    def _copy_uuid(self) -> None:
        a = self._current()
        if not a:
            return
        if not a.uuid:
            self.message.emit("!" + tr("acc.no_uuid"))
            return
        QApplication.clipboard().setText(a.uuid)
        self.message.emit(tr("acc.copied_uuid"))

    def _copy_nick(self) -> None:
        a = self._current()
        if a:
            QApplication.clipboard().setText(a.name)
            self.message.emit(tr("acc.copied_nick", n=a.name))

    def _open(self) -> None:
        a = self._current()
        if not a:
            return
        if open_folder(a.path):
            self.message.emit(tr("toast.opened"))
        else:
            self.message.emit("!" + tr("toast.no_path", p=a.path[:80]))

    def _clear_history(self) -> None:
        if not history.load():
            self.message.emit("!" + tr("acc.history_empty"))
            return
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(tr("acc.confirm_clear.title"))
        box.setText(tr("acc.confirm_clear.text"))
        yes = box.addButton(tr("btn.yes"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr("btn.no"), QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() is yes:
            if history.clear():
                self.message.emit(tr("acc.cleared"))
            else:
                self.message.emit("!" + tr("msg.error", err=str(history.path())))
            self.refresh()
            self.history_changed.emit()

    # ---- view ----------------------------------------------------------
    def refresh(self) -> None:
        has = bool(self.accounts)
        self.table.setVisible(has)
        self.empty.setVisible(not has)
        self.empty_title.setText(tr("acc.empty_title") if self.scanned else tr("overview.no_scan"))
        self.empty_hint.setText(tr("acc.empty_hint") if self.scanned else "")
        for b in (self.b_uuid, self.b_nick, self.b_open):
            b.setEnabled(has)
        self.table.setRowCount(len(self.accounts))
        for i, a in enumerate(self.accounts):
            for j, v in enumerate((a.launcher, a.name, a.uuid or "—", tr(f"acc.kind.{a.kind}"), a.path)):
=======
        self.refresh()

    def _current(self) -> Account | None:
        r = self.table.currentRow()
        return self.accounts[r] if 0 <= r < len(self.accounts) else None

    def _copy(self, attr: str) -> None:
        a = self._current()
        if a:
            QApplication.clipboard().setText(getattr(a, attr))

    def _open(self) -> None:
        a = self._current()
        if a:
            open_folder(a.path)

    def _clear_history(self) -> None:
        history.clear()
        self.refresh()

    def refresh(self) -> None:
        self.table.setRowCount(len(self.accounts))
        for i, a in enumerate(self.accounts):
            for j, v in enumerate((a.launcher, a.name, a.uuid, tr(f"acc.kind.{a.kind}"), a.path)):
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
                it = QTableWidgetItem(v)
                if j == 3 and a.kind == "offline":
                    it.setForeground(QColor("#FFD60A"))
                self.table.setItem(i, j, it)
<<<<<<< HEAD
        self.table.setColumnWidth(0, 130)
        self.table.setColumnWidth(1, 150)
        self.table.setColumnWidth(2, 290)
        self.table.setColumnWidth(3, 130)

        icons = {"found": "✔", "empty": "○", "missing": "·", "error": "✖", "unsupported": "—"}
        lines = [f"{icons.get(s.status, '?')} {s.launcher}: {s.path}  [{tr('acc.src.' + s.status)}"
                 + (f", {s.count}" if s.count else "") + "]" for s in self.sources]
        self.src_view.setPlainText("\n".join(lines))
        self.src_view.setVisible(bool(lines))
        self.t_src.setVisible(bool(lines))

        items = list(reversed(history.load()))
        self.hist.setVisible(bool(items))
        self.hist_empty.setVisible(not items)
        self.b_clear.setEnabled(bool(items))
=======
        items = list(reversed(history.load()))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.hist.setRowCount(len(items))
        for i, h in enumerate(items):
            c = h.get("counts", {})
            v = h.get("verdict", "clean")
<<<<<<< HEAD
            vi = QTableWidgetItem(tr(f"verdict.{v}") if v in ("clean", "warning", "detected") else v)
            vi.setForeground(QColor(theme.VERDICT_COLORS.get(v, theme.TEXT)))
            target = h.get("target", "") if h.get("profile") == "custom" else ""
            vals = [i18n.format_dt(h.get("ts")), tr(f"profile.{h.get('profile', 'quick')}") + (f"  {target}" if target else "")]
=======
            vi = QTableWidgetItem(tr(f"verdict.{v}"))
            vi.setForeground(QColor(theme.VERDICT_COLORS.get(v, theme.TEXT)))
            vals = [i18n.format_dt(h.get("ts")), tr(f"profile.{h.get('profile', 'quick')}")]
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
            for j, v_ in enumerate(vals):
                self.hist.setItem(i, j, QTableWidgetItem(v_))
            self.hist.setItem(i, 2, vi)
            self.hist.setItem(i, 3, QTableWidgetItem(
                f"{c.get('HIGH', 0)}/{c.get('MEDIUM', 0)}/{c.get('LOW', 0)}/{c.get('INFO', 0)}"))
            self.hist.setItem(i, 4, QTableWidgetItem(str(h.get("files", 0))))
<<<<<<< HEAD
            self.hist.setItem(i, 5, QTableWidgetItem(f"{h.get('duration', 0)} s"))
        self.hist.setColumnWidth(0, 190)
        self.hist.setColumnWidth(1, 220)
        self.hist.setColumnWidth(2, 140)
        self.hist.setColumnWidth(3, 130)
        self.hist_path.setText(tr("acc.history_path", p=str(history.path())))
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def retranslate(self) -> None:
        self.t1.setText(tr("acc.profiles_title"))
        self.t2.setText(tr("acc.history_title"))
<<<<<<< HEAD
        self.t_src.setText(tr("acc.sources_title"))
        self.privacy.setText(tr("acc.privacy"))
        self.hist_empty.setText(tr("acc.history_empty"))
=======
        self.privacy.setText(tr("acc.privacy"))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.b_uuid.setText(tr("acc.btn.copy_uuid"))
        self.b_nick.setText(tr("acc.btn.copy_nick"))
        self.b_open.setText(tr("btn.open_folder"))
        self.b_clear.setText(tr("acc.btn.clear_history"))
        self.table.setHorizontalHeaderLabels([tr("acc.col.launcher"), tr("acc.col.nick"), tr("acc.col.uuid"),
                                              tr("acc.col.type"), tr("acc.col.path")])
<<<<<<< HEAD
        self.hist.setHorizontalHeaderLabels([tr("acc.hist.time"), tr("acc.hist.target"), tr("acc.hist.verdict"),
                                             tr("acc.hist.counts"), tr("acc.hist.files"), tr("acc.hist.duration")])
=======
        self.hist.setHorizontalHeaderLabels([tr("acc.hist.time"), tr("acc.hist.profile"), tr("acc.hist.verdict"),
                                             tr("acc.hist.counts"), tr("acc.hist.files")])
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.refresh()
