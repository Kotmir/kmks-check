from __future__ import annotations

import shutil
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
<<<<<<< HEAD
from PySide6.QtWidgets import (QAbstractItemView, QFileDialog, QHBoxLayout, QHeaderView, QLabel,
=======
from PySide6.QtWidgets import (QAbstractItemView, QFileDialog, QHBoxLayout, QHeaderView, QLabel, QPushButton,
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
                               QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget)

from core.config import Settings, user_rules_dir
from core.engine import build_ruleset
from core.i18n import i18n, tr
from core.utils import open_folder, sha256_file
from scanners.base import ScanContext
from scanners.minecraft import check_file
from .. import theme
<<<<<<< HEAD
from ..widgets import QPushButton
from PySide6.QtCore import Signal


class YaraTab(QWidget):
    message = Signal(str)

=======


class YaraTab(QWidget):
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        self.ruleset = build_ruleset(settings)
        self._loading = False

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        self.lib = QLabel()
        self.lib.setWordWrap(True)
        lay.addWidget(self.lib)
        self.title = QLabel()
        self.title.setObjectName("section")
        lay.addWidget(self.title)

        self.table = QTableWidget(0, 6)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        h.setStretchLastSection(True)
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(1, 170)
        self.table.setColumnWidth(2, 220)
        self.table.setColumnWidth(3, 80)
        self.table.setColumnWidth(4, 220)
        lay.addWidget(self.table, 3)

        row = QHBoxLayout()
        self.b_reload, self.b_folder, self.b_add, self.b_test = (QPushButton() for _ in range(4))
        for b in (self.b_reload, self.b_folder, self.b_add, self.b_test):
            row.addWidget(b)
        row.addStretch(1)
        lay.addLayout(row)

        self.files_lbl = QLabel()
        self.files_lbl.setObjectName("muted")
        self.files_lbl.setWordWrap(True)
        lay.addWidget(self.files_lbl)
        self.test_title = QLabel()
        self.test_title.setObjectName("section")
        lay.addWidget(self.test_title)
        self.out = QTextEdit()
        self.out.setReadOnly(True)
        lay.addWidget(self.out, 2)

        self.table.itemChanged.connect(self._toggled)
        self.b_reload.clicked.connect(self.reload)
<<<<<<< HEAD
        self.b_folder.clicked.connect(self._folder)
=======
        self.b_folder.clicked.connect(lambda: open_folder(str(user_rules_dir())))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.b_add.clicked.connect(self._add)
        self.b_test.clicked.connect(self._test)
        self.retranslate()

    def reload(self) -> None:
        i18n.reload()
        self.ruleset = build_ruleset(self.settings)
        self.refresh()
<<<<<<< HEAD
        self.message.emit(tr("yara.reloaded", n=len(self.ruleset.rules)))
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def refresh(self) -> None:
        from core.rules_engine import HAS_YARA
        self.lib.setText(tr("yara.lib_ok") if HAS_YARA else tr("yara.lib_missing"))
        self.lib.setStyleSheet(f"color:{theme.LIME if HAS_YARA else '#FFD60A'};")
        self._loading = True
        rules = self.ruleset.rules
        self.table.setRowCount(len(rules))
        for i, r in enumerate(rules):
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            chk.setCheckState(Qt.CheckState.Checked if r.enabled else Qt.CheckState.Unchecked)
            chk.setData(Qt.ItemDataRole.UserRole, r.id)
            self.table.setItem(i, 0, chk)
            self.table.setItem(i, 1, QTableWidgetItem(r.id))
            self.table.setItem(i, 2, QTableWidgetItem(r.name))
            risk = QTableWidgetItem(r.risk)
            risk.setForeground(QColor(theme.RISK_COLORS.get(r.risk, theme.TEXT)))
            self.table.setItem(i, 3, risk)
            self.table.setItem(i, 4, QTableWidgetItem(", ".join(r.targets)))
            self.table.setItem(i, 5, QTableWidgetItem(tr(f"yara.src.{r.source}")))
        self._loading = False
        names = ", ".join(p.name for p in self.ruleset.yara_files) or "—"
        self.files_lbl.setText(f"{tr('yara.files_title')}: {names}")

    def _toggled(self, item: QTableWidgetItem) -> None:
        if self._loading or item.column() != 0:
            return
        rid = item.data(Qt.ItemDataRole.UserRole)
        disabled = set(self.settings.get("disabled_rules", []))
        if item.checkState() == Qt.CheckState.Checked:
            disabled.discard(rid)
        else:
            disabled.add(rid)
        self.settings["disabled_rules"] = sorted(disabled)
        for r in self.ruleset.rules:
            if r.id == rid:
                r.enabled = rid not in disabled
<<<<<<< HEAD
        self.message.emit(tr("yara.toggle_on") if item.checkState() == Qt.CheckState.Checked else tr("yara.toggle_off"))

    def _folder(self) -> None:
        if open_folder(str(user_rules_dir())):
            self.message.emit(tr("yara.folder_opened"))
        else:
            self.message.emit("!" + tr("msg.no_folder"))
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def _add(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(self, tr("yara.btn.add"), "", tr("dlg.rules_filter"))
        for p in paths:
            try:
                shutil.copy2(p, user_rules_dir() / Path(p).name)
                self.out.append(tr("yara.added", name=Path(p).name))
            except OSError as e:
                self.out.append(tr("msg.error", err=str(e)))
        if paths:
            self.reload()

    def _test(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("dlg.test_file"), "", tr("dlg.any_file"))
        if not path:
            return
<<<<<<< HEAD
        self.message.emit(tr("util.running"))
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        ctx = ScanContext(build_ruleset(self.settings), profile="custom")
        check_file(ctx, Path(path), "test", deep=True)
        lines = [path, tr("yara.test_hash", h=sha256_file(path) or "—"), ""]
        if not ctx.result.findings:
            lines.append(tr("yara.test_none"))
        for f in ctx.result.findings:
            lines.append(tr("yara.test_hit", risk=f.risk, rule=f.rule_id,
                            why=f"{i18n.pick(f.desc, f.rule_name)} ({f.matched})"))
        lines += [""] + ctx.result.errors
        self.out.setPlainText("\n".join(lines))

    def retranslate(self) -> None:
        self.title.setText(tr("yara.rules_title"))
        self.test_title.setText(tr("yara.test_title"))
        self.b_reload.setText(tr("yara.btn.reload"))
        self.b_folder.setText(tr("yara.btn.folder"))
        self.b_add.setText(tr("yara.btn.add"))
        self.b_test.setText(tr("yara.btn.test"))
        self.table.setHorizontalHeaderLabels([tr("yara.col.enabled"), tr("yara.col.id"), tr("yara.col.name"),
                                              tr("yara.col.risk"), tr("yara.col.targets"), tr("yara.col.source")])
        self.refresh()
