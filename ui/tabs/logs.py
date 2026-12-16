from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from core.i18n import i18n, tr
from core.models import ACTIONS, Event, ScanResult
from .. import theme

MAX_ROWS = 5000


class FileLogsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.events: list[Event] = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)

        bar = QHBoxLayout()
        self.filter = QComboBox()
        self.search = QLineEdit()
        self.count = QLabel()
        self.count.setObjectName("muted")
        bar.addWidget(self.filter)
        bar.addWidget(self.search, 1)
        bar.addWidget(self.count)
        lay.addLayout(bar)

        self.table = QTableWidget(0, 4)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        lay.addWidget(self.table, 1)

        self.filter.currentIndexChanged.connect(self.refresh)
        self.search.textChanged.connect(self.refresh)
        self._fill_filter()
        self.retranslate()

    def _fill_filter(self) -> None:
        cur = self.filter.currentData()
        self.filter.blockSignals(True)
        self.filter.clear()
        self.filter.addItem(tr("logs.filter.all"), "")
        for a in ACTIONS:
            self.filter.addItem(tr(f"action.{a}"), a)
        idx = max(self.filter.findData(cur), 0) if cur is not None else 0
        self.filter.setCurrentIndex(idx)
        self.filter.blockSignals(False)

    def set_result(self, res: ScanResult | None) -> None:
        self.events = list(res.events) if res else []
        self.refresh()

    def refresh(self) -> None:
        act = self.filter.currentData() or ""
        q = self.search.text().strip().lower()
        rows = [e for e in self.events if (not act or e.action == act) and (not q or q in e.path.lower())]
        self.count.setText(tr("logs.count", n=len(rows)))
        self.table.setUpdatesEnabled(False)
        self.table.setRowCount(min(len(rows), MAX_ROWS))
        for i, e in enumerate(rows[:MAX_ROWS]):
            a = QTableWidgetItem(tr(f"action.{e.action}"))
            a.setForeground(QColor(theme.ACTION_COLORS.get(e.action, theme.TEXT)))
            self.table.setItem(i, 0, a)
            p = QTableWidgetItem(e.path)
            p.setToolTip(e.note or e.path)
            self.table.setItem(i, 1, p)
            self.table.setItem(i, 2, QTableWidgetItem(i18n.format_dt(e.ts)))
            self.table.setItem(i, 3, QTableWidgetItem(e.source))
        self.table.setUpdatesEnabled(True)

    def retranslate(self) -> None:
        self._fill_filter()
        self.search.setPlaceholderText(tr("logs.search"))
        self.table.setHorizontalHeaderLabels([tr("logs.col.action"), tr("logs.col.path"),
                                              tr("logs.col.time"), tr("logs.col.source")])
        self.refresh()
