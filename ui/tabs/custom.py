from __future__ import annotations

import json

<<<<<<< HEAD
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, QHBoxLayout,
                               QHeaderView, QLabel, QLineEdit, QListWidget, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from core import custom_detects as cd
from core.config import Settings
from core.i18n import tr
from .. import theme
from ..widgets import QPushButton


class DetectDialog(QDialog):
    """Create / edit one custom detection with live validation."""

    def __init__(self, parent, existing: list[dict], item: dict | None = None) -> None:
        super().__init__(parent)
        self.existing = existing
        self.item = cd.normalize(item) if item else cd.normalize({"pattern": "x"})
        self.editing = item is not None
        self.result_item: dict | None = None
        self.setWindowTitle(tr("custom.dlg.edit") if self.editing else tr("custom.dlg.add"))
        self.setMinimumWidth(480)
        form = QFormLayout()
        self.pattern = QLineEdit(self.item["pattern"] if self.editing else "")
        self.kind = QComboBox()
        for k in cd.KINDS:
            self.kind.addItem(tr(f"custom.kind.{k}"), k)
        self.kind.setCurrentIndex(max(self.kind.findData(self.item["kind"]), 0))
        self.risk = QComboBox()
        for r in cd.RISKS:
            self.risk.addItem(r, r)
        self.risk.setCurrentIndex(max(self.risk.findData(self.item["risk"]), 0))
        self.note = QLineEdit(self.item["note"])
        self.enabled = QCheckBox(tr("custom.dlg.enabled"))
        self.enabled.setChecked(self.item["enabled"])
        form.addRow(tr("custom.dlg.pattern"), self.pattern)
        form.addRow(tr("custom.dlg.kind"), self.kind)
        form.addRow(tr("custom.dlg.risk"), self.risk)
        form.addRow(tr("custom.dlg.note"), self.note)
        form.addRow("", self.enabled)
        lay = QVBoxLayout(self)
        lay.addLayout(form)
        hint = QLabel(tr("custom.dlg.hint"))
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        self.err = QLabel("")
        self.err.setStyleSheet("color:#FF4D4D;")
        self.err.setWordWrap(True)
        lay.addWidget(self.err)
        row = QHBoxLayout()
        row.addStretch(1)
        ok, cancel = QPushButton(tr("btn.save")), QPushButton(tr("btn.cancel"))
        ok.setObjectName("primary")
        row.addWidget(cancel)
        row.addWidget(ok)
        lay.addLayout(row)
        ok.clicked.connect(self._accept)
        cancel.clicked.connect(self.reject)
        self.pattern.returnPressed.connect(self._accept)

    def _accept(self) -> None:
        cand = {"id": self.item["id"], "pattern": self.pattern.text().strip(), "kind": self.kind.currentData(),
                "risk": self.risk.currentData(), "note": self.note.text().strip(), "enabled": self.enabled.isChecked()}
        err = cd.validate(cand, self.existing, self.item["id"] if self.editing else "")
        if err:
            self.err.setText(tr(f"custom.err.{err}"))
            return
        self.result_item = cd.normalize(cand)
        self.accept()


class CustomTab(QWidget):
    message = Signal(str)          # "!text" = warning toast
    changed = Signal()
    rescan_requested = Signal()
=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 14, 14, 14)
<<<<<<< HEAD
        cols = QHBoxLayout()
        root.addLayout(cols, 1)

=======

        cols = QHBoxLayout()
        root.addLayout(cols, 1)

        # --- detections
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        left = QVBoxLayout()
        self.t1 = QLabel()
        self.t1.setObjectName("section")
        left.addWidget(self.t1)
<<<<<<< HEAD
        self.table = QTableWidget(0, 5)
=======
        self.table = QTableWidget(0, 3)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
<<<<<<< HEAD
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        h.setStretchLastSection(True)
        left.addWidget(self.table, 1)
        row = QHBoxLayout()
        self.b_add, self.b_edit, self.b_remove = QPushButton(), QPushButton(), QPushButton()
        self.b_add.setObjectName("primary")
        self.b_remove.setObjectName("danger")
        for b in (self.b_add, self.b_edit, self.b_remove):
            row.addWidget(b)
        row.addStretch(1)
        left.addLayout(row)
        cols.addLayout(left, 3)

=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        right = QVBoxLayout()
        self.t2 = QLabel()
        self.t2.setObjectName("section")
        self.t2.setWordWrap(True)
        right.addWidget(self.t2)
        self.wl = QListWidget()
        self.wl.setAlternatingRowColors(True)
<<<<<<< HEAD
        self.wl.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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
<<<<<<< HEAD
        self.b_imp, self.b_exp, self.b_rescan = QPushButton(), QPushButton(), QPushButton()
        for b in (self.b_imp, self.b_exp, self.b_rescan):
            bottom.addWidget(b)
        bottom.addStretch(1)
        root.addLayout(bottom)
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        root.addWidget(self.note)

        self.b_add.clicked.connect(self._add)
        self.b_edit.clicked.connect(self._edit)
        self.b_remove.clicked.connect(self._remove)
        self.table.cellDoubleClicked.connect(lambda *_: self._edit())
        self.table.itemChanged.connect(self._toggled)
=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.b_wl_add.clicked.connect(self._wl_add)
        self.wl_in.returnPressed.connect(self._wl_add)
        self.b_wl_remove.clicked.connect(self._wl_remove)
        self.b_imp.clicked.connect(self._import)
        self.b_exp.clicked.connect(self._export)
<<<<<<< HEAD
        self.b_rescan.clicked.connect(self.rescan_requested.emit)
        self._loading = False
        self.retranslate()

    # ---- storage -------------------------------------------------------
    def _items(self) -> list[dict]:
        return cd.normalize_all(self.settings.get("custom_detections", []))

    def _save(self, items: list[dict]) -> None:
=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.settings["custom_detections"] = items
        self.refresh()
        self.changed.emit()

<<<<<<< HEAD
    def _selected_rows(self) -> list[int]:
        return sorted({i.row() for i in self.table.selectedItems()})

    # ---- detections ----------------------------------------------------
    def _add(self) -> None:
        items = self._items()
        dlg = DetectDialog(self, items)
        if dlg.exec() and dlg.result_item:
            items.append(dlg.result_item)
            self._save(items)
            self.message.emit(tr("custom.saved"))

    def _edit(self) -> None:
        rows = self._selected_rows()
        items = self._items()
        if not rows or rows[0] >= len(items):
            self.message.emit("!" + tr("toast.select_first"))
            return
        dlg = DetectDialog(self, items, items[rows[0]])
        if dlg.exec() and dlg.result_item:
            items[rows[0]] = dlg.result_item
            self._save(items)
            self.message.emit(tr("custom.saved"))

    def _remove(self) -> None:
        rows = self._selected_rows()
        if not rows:
            self.message.emit("!" + tr("toast.select_first"))
            return
        items = self._items()
        keep = [it for i, it in enumerate(items) if i not in rows]
        self._save(keep)
        self.message.emit(tr("custom.removed", n=len(items) - len(keep)))

    def _toggled(self, item: QTableWidgetItem) -> None:
        if self._loading or item.column() != 0:
            return
        items = self._items()
        row = item.row()
        if 0 <= row < len(items):
            on = item.checkState() == Qt.CheckState.Checked
            items[row]["enabled"] = on
            self.settings["custom_detections"] = items
            self.refresh_row_style()
            self.changed.emit()
            self.message.emit(tr("custom.toggled_on") if on else tr("custom.toggled_off"))

    # ---- whitelist -----------------------------------------------------
    def _wl_add(self) -> None:
        wl = list(self.settings.get("whitelist", []))
        err = cd.validate_whitelist_entry(self.wl_in.text(), wl)
        if err:
            self.message.emit("!" + tr(f"custom.err.{err}"))
            return
        w = self.wl_in.text().strip().lower()
        wl.append(w)
        self.settings["whitelist"] = wl
        self.wl_in.clear()
        self.refresh()
        self.changed.emit()
        self.message.emit(tr("custom.wl_added", w=w))

    def _wl_remove(self) -> None:
        sel = {i.text() for i in self.wl.selectedItems()}
        if not sel:
            self.message.emit("!" + tr("toast.select_first"))
            return
        self.settings["whitelist"] = [w for w in self.settings.get("whitelist", []) if w not in sel]
        self.refresh()
        self.changed.emit()
        self.message.emit(tr("custom.wl_removed", n=len(sel)))
=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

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
<<<<<<< HEAD
            self.message.emit("!" + tr("msg.error", err=str(e)))
=======
            self.message.emit(tr("msg.error", err=str(e)))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def _import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("custom.btn.import"), "", tr("dlg.json_filter"))
        if not path:
            return
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
<<<<<<< HEAD
            if not isinstance(data, dict):
                raise ValueError("JSON object expected")
            good = []
            for d in cd.normalize_all(data.get("custom_detections", [])):
                if not cd.validate(d, good, d["id"]):          # silently drop invalid / duplicate entries
                    good.append(d)
            wl = cd.normalize_whitelist(data.get("whitelist", []))
            self.settings["custom_detections"] = good
            self.settings["whitelist"] = wl
            self.settings["disabled_rules"] = [str(x) for x in data.get("disabled_rules", [])]
            self.refresh()
            self.changed.emit()
            self.message.emit(tr("custom.import_ok", n=len(good), w=len(wl)))
        except (OSError, ValueError, AttributeError) as e:
            self.message.emit("!" + tr("custom.import_fail", err=str(e)))

    # ---- view ----------------------------------------------------------
    def refresh_row_style(self) -> None:
        items = self._items()
        for i, d in enumerate(items):
            for j in range(1, 5):
                it = self.table.item(i, j)
                if it is not None and j != 3:
                    it.setForeground(QColor(theme.TEXT if d["enabled"] else theme.MUTED))

    def refresh(self) -> None:
        self._loading = True
        items = self._items()
        self.table.setRowCount(len(items))
        for i, d in enumerate(items):
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            chk.setCheckState(Qt.CheckState.Checked if d["enabled"] else Qt.CheckState.Unchecked)
            self.table.setItem(i, 0, chk)
            self.table.setItem(i, 1, QTableWidgetItem(d["pattern"]))
            self.table.setItem(i, 2, QTableWidgetItem(tr(f"custom.kind.{d['kind']}")))
            r = QTableWidgetItem(d["risk"])
            r.setForeground(QColor(theme.RISK_COLORS.get(d["risk"], theme.TEXT)))
            self.table.setItem(i, 3, r)
            self.table.setItem(i, 4, QTableWidgetItem(d["note"]))
        self.table.setColumnWidth(0, 55)
        self.table.setColumnWidth(1, 220)
        self.table.setColumnWidth(2, 150)
        self.table.setColumnWidth(3, 80)
        self.refresh_row_style()
        self.wl.clear()
        self.wl.addItems(self.settings.get("whitelist", []))
        self._loading = False
=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def retranslate(self) -> None:
        self.t1.setText(tr("custom.detections"))
        self.t2.setText(tr("custom.whitelist"))
<<<<<<< HEAD
        self.table.setHorizontalHeaderLabels([tr("custom.col.enabled"), tr("custom.col.pattern"), tr("custom.col.kind"),
                                              tr("custom.col.risk"), tr("custom.col.note")])
        self.wl_in.setPlaceholderText(tr("custom.whitelist_ph"))
        self.b_add.setText(tr("custom.btn.add_new"))
        self.b_edit.setText(tr("custom.btn.edit"))
=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.b_remove.setText(tr("custom.btn.remove"))
        self.b_wl_add.setText(tr("custom.btn.add"))
        self.b_wl_remove.setText(tr("custom.btn.remove"))
        self.b_imp.setText(tr("custom.btn.import"))
        self.b_exp.setText(tr("custom.btn.export"))
<<<<<<< HEAD
        self.b_rescan.setText(tr("custom.btn.rescan"))
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.note.setText(tr("custom.applied"))
        self.refresh()
