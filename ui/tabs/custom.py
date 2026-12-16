from __future__ import annotations

import json

from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QFileDialog, QHBoxLayout, QHeaderView, QLabel,
                               QLineEdit, QListWidget, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout,
                               QWidget)
from PySide6.QtCore import Signal

from core.config import Settings
from core.i18n import tr
from .. import theme

KINDS = ("keyword", "path", "extension", "mod", "process")
RISK_LIST = ("HIGH", "MEDIUM", "LOW", "INFO")


class CustomTab(QWidget):
    message = Signal(str)
    changed = Signal()

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 14, 14, 14)

        cols = QHBoxLayout()
        root.addLayout(cols, 1)

        # --- detections
        left = QVBoxLayout()
        self.t1 = QLabel()
        self.t1.setObjectName("section")
        left.addWidget(self.t1)
        self.table = QTableWidget(0, 3)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        left.addWidget(self.table, 1)
        add = QHBoxLayout()
        self.pattern = QLineEdit()
        self.kind = QComboBox()
        self.risk = QComboBox()
        self.b_add = QPushButton()
        self.b_add.setObjectName("primary")
        add.addWidget(self.pattern, 1)
        add.addWidget(self.kind)
        add.addWidget(self.risk)
        add.addWidget(self.b_add)
        left.addLayout(add)
        self.b_remove = QPushButton()
        left.addWidget(self.b_remove)
        cols.addLayout(left, 3)

        # --- whitelist
        right = QVBoxLayout()
        self.t2 = QLabel()
        self.t2.setObjectName("section")
        self.t2.setWordWrap(True)
        right.addWidget(self.t2)
        self.wl = QListWidget()
        self.wl.setAlternatingRowColors(True)
        right.addWidget(self.wl, 1)
        wadd = QHBoxLayout()
        self.wl_in = QLineEdit()
        self.b_wl_add = QPushButton()
        wadd.addWidget(self.wl_in, 1)
        wadd.addWidget(self.b_wl_add)
        right.addLayout(wadd)
        self.b_wl_remove = QPushButton()
        right.addWidget(self.b_wl_remove)
        cols.addLayout(right, 2)

        bottom = QHBoxLayout()
        self.b_imp, self.b_exp = QPushButton(), QPushButton()
        self.note = QLabel()
        self.note.setObjectName("muted")
        bottom.addWidget(self.b_imp)
        bottom.addWidget(self.b_exp)
        bottom.addStretch(1)
        bottom.addWidget(self.note)
        root.addLayout(bottom)

        self.b_add.clicked.connect(self._add)
        self.pattern.returnPressed.connect(self._add)
        self.b_remove.clicked.connect(self._remove)
        self.b_wl_add.clicked.connect(self._wl_add)
        self.wl_in.returnPressed.connect(self._wl_add)
        self.b_wl_remove.clicked.connect(self._wl_remove)
        self.b_imp.clicked.connect(self._import)
        self.b_exp.clicked.connect(self._export)
        self.retranslate()

    # ---- detections ----------------------------------------------------
    def _items(self) -> list[dict]:
        return list(self.settings.get("custom_detections", []))

    def _add(self) -> None:
        p = self.pattern.text().strip()
        if not p:
            return
        items = self._items()
        items.append({"pattern": p, "kind": self.kind.currentData(), "risk": self.risk.currentData()})
        self.settings["custom_detections"] = items
        self.pattern.clear()
        self.refresh()
        self.changed.emit()

    def _remove(self) -> None:
        rows = sorted({i.row() for i in self.table.selectedItems()}, reverse=True)
        items = self._items()
        for r in rows:
            if 0 <= r < len(items):
                items.pop(r)
        self.settings["custom_detections"] = items
        self.refresh()
        self.changed.emit()

    # ---- whitelist -----------------------------------------------------
    def _wl_add(self) -> None:
        t = self.wl_in.text().strip().lower()
        if not t:
            return
        wl = list(self.settings.get("whitelist", []))
        if t not in wl:
            wl.append(t)
            self.settings["whitelist"] = wl
        self.wl_in.clear()
        self.refresh()
        self.changed.emit()

    def _wl_remove(self) -> None:
        sel = {i.text() for i in self.wl.selectedItems()}
        self.settings["whitelist"] = [w for w in self.settings.get("whitelist", []) if w not in sel]
        self.refresh()
        self.changed.emit()

    # ---- import / export ----------------------------------------------
    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, tr("custom.btn.export"), "kotmir_rules.json", tr("dlg.json_filter"))
        if not path:
            return
        try:
            data = {"custom_detections": self._items(), "whitelist": self.settings.get("whitelist", []),
                    "disabled_rules": self.settings.get("disabled_rules", [])}
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.message.emit(tr("custom.export_ok", path=path))
        except OSError as e:
            self.message.emit(tr("msg.error", err=str(e)))

    def _import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("custom.btn.import"), "", tr("dlg.json_filter"))
        if not path:
            return
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
            dets = [d for d in data.get("custom_detections", []) if isinstance(d, dict) and d.get("pattern")]
            for d in dets:
                d["kind"] = d.get("kind") if d.get("kind") in KINDS else "keyword"
                d["risk"] = str(d.get("risk", "MEDIUM")).upper() if str(d.get("risk", "")).upper() in RISK_LIST else "MEDIUM"
            self.settings["custom_detections"] = dets
            self.settings["whitelist"] = [str(w) for w in data.get("whitelist", [])]
            self.settings["disabled_rules"] = [str(w) for w in data.get("disabled_rules", [])]
            self.message.emit(tr("custom.import_ok"))
            self.refresh()
            self.changed.emit()
        except (OSError, ValueError, AttributeError) as e:
            self.message.emit(tr("custom.import_fail", err=str(e)))

    # ---- view ----------------------------------------------------------
    def refresh(self) -> None:
        items = self._items()
        self.table.setRowCount(len(items))
        for i, d in enumerate(items):
            self.table.setItem(i, 0, QTableWidgetItem(d.get("pattern", "")))
            self.table.setItem(i, 1, QTableWidgetItem(tr(f"custom.kind.{d.get('kind', 'keyword')}")))
            r = QTableWidgetItem(d.get("risk", "MEDIUM"))
            r.setForeground(QColor(theme.RISK_COLORS.get(d.get("risk", "MEDIUM"), theme.TEXT)))
            self.table.setItem(i, 2, r)
        self.wl.clear()
        self.wl.addItems(self.settings.get("whitelist", []))

    def retranslate(self) -> None:
        self.t1.setText(tr("custom.detections"))
        self.t2.setText(tr("custom.whitelist"))
        self.table.setHorizontalHeaderLabels([tr("custom.col.pattern"), tr("custom.col.kind"), tr("custom.col.risk")])
        self.pattern.setPlaceholderText(tr("custom.pattern_ph"))
        self.wl_in.setPlaceholderText(tr("custom.whitelist_ph"))
        k, r = self.kind.currentIndex(), self.risk.currentIndex()
        self.kind.clear()
        for key in KINDS:
            self.kind.addItem(tr(f"custom.kind.{key}"), key)
        self.risk.clear()
        for key in RISK_LIST:
            self.risk.addItem(key, key)
        self.kind.setCurrentIndex(max(k, 0))
        self.risk.setCurrentIndex(r if r >= 0 else 1)
        self.b_add.setText(tr("custom.btn.add"))
        self.b_remove.setText(tr("custom.btn.remove"))
        self.b_wl_add.setText(tr("custom.btn.add"))
        self.b_wl_remove.setText(tr("custom.btn.remove"))
        self.b_imp.setText(tr("custom.btn.import"))
        self.b_exp.setText(tr("custom.btn.export"))
        self.note.setText(tr("custom.applied"))
        self.refresh()
