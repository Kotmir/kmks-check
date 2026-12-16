from __future__ import annotations

from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QHBoxLayout, QHeaderView, QLabel, QPushButton,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from core import history
from core.i18n import i18n, tr
from core.models import Account, ScanResult
from core.utils import open_folder
from .. import theme


def _table(cols: int) -> QTableWidget:
    t = QTableWidget(0, cols)
    t.setAlternatingRowColors(True)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return t


class AccountsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.accounts: list[Account] = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)

        self.t1 = QLabel()
        self.t1.setObjectName("section")
        lay.addWidget(self.t1)
        self.privacy = QLabel()
        self.privacy.setObjectName("muted")
        self.privacy.setWordWrap(True)
        lay.addWidget(self.privacy)
        self.table = _table(5)
        lay.addWidget(self.table, 3)

        row = QHBoxLayout()
        self.b_uuid, self.b_nick, self.b_open = QPushButton(), QPushButton(), QPushButton()
        for b in (self.b_uuid, self.b_nick, self.b_open):
            row.addWidget(b)
        row.addStretch(1)
        lay.addLayout(row)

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
        self.b_open.clicked.connect(self._open)
        self.b_clear.clicked.connect(self._clear_history)
        self.retranslate()

    def set_result(self, res: ScanResult | None) -> None:
        self.accounts = list(res.accounts) if res else []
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
                it = QTableWidgetItem(v)
                if j == 3 and a.kind == "offline":
                    it.setForeground(QColor("#FFD60A"))
                self.table.setItem(i, j, it)
        items = list(reversed(history.load()))
        self.hist.setRowCount(len(items))
        for i, h in enumerate(items):
            c = h.get("counts", {})
            v = h.get("verdict", "clean")
            vi = QTableWidgetItem(tr(f"verdict.{v}"))
            vi.setForeground(QColor(theme.VERDICT_COLORS.get(v, theme.TEXT)))
            vals = [i18n.format_dt(h.get("ts")), tr(f"profile.{h.get('profile', 'quick')}")]
            for j, v_ in enumerate(vals):
                self.hist.setItem(i, j, QTableWidgetItem(v_))
            self.hist.setItem(i, 2, vi)
            self.hist.setItem(i, 3, QTableWidgetItem(
                f"{c.get('HIGH', 0)}/{c.get('MEDIUM', 0)}/{c.get('LOW', 0)}/{c.get('INFO', 0)}"))
            self.hist.setItem(i, 4, QTableWidgetItem(str(h.get("files", 0))))

    def retranslate(self) -> None:
        self.t1.setText(tr("acc.profiles_title"))
        self.t2.setText(tr("acc.history_title"))
        self.privacy.setText(tr("acc.privacy"))
        self.b_uuid.setText(tr("acc.btn.copy_uuid"))
        self.b_nick.setText(tr("acc.btn.copy_nick"))
        self.b_open.setText(tr("btn.open_folder"))
        self.b_clear.setText(tr("acc.btn.clear_history"))
        self.table.setHorizontalHeaderLabels([tr("acc.col.launcher"), tr("acc.col.nick"), tr("acc.col.uuid"),
                                              tr("acc.col.type"), tr("acc.col.path")])
        self.hist.setHorizontalHeaderLabels([tr("acc.hist.time"), tr("acc.hist.profile"), tr("acc.hist.verdict"),
                                             tr("acc.hist.counts"), tr("acc.hist.files")])
        self.refresh()
