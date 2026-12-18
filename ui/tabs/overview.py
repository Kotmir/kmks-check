from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget

from core.i18n import tr
from core.models import RISKS, ScanResult
from core.utils import open_folder
from ..widgets import CounterBadge, FindingCard, QPushButton, VerdictBanner, fade_in

MAX_CARDS = 300


class OverviewTab(QWidget):
    export_requested = Signal()
    message = Signal(str)          # "!text" = warning toast

    def __init__(self) -> None:
        super().__init__()
        self.result: ScanResult | None = None
        self.selected: FindingCard | None = None
        self.cards: list[FindingCard] = []

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)

        self.banner = VerdictBanner()
        lay.addWidget(self.banner)

        row = QHBoxLayout()
        self.counters = {r: CounterBadge(r) for r in ("HIGH", "MEDIUM", "LOW", "INFO")}
        for c in self.counters.values():
            row.addWidget(c)
        lay.addLayout(row)

        self.summary = QLabel()
        self.summary.setObjectName("muted")
        lay.addWidget(self.summary)

        self.log_title = QLabel()
        self.log_title.setObjectName("section")
        lay.addWidget(self.log_title)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.holder = QWidget()
        self.cards_lay = QVBoxLayout(self.holder)
        self.cards_lay.setContentsMargins(0, 0, 4, 0)
        self.cards_lay.setSpacing(8)
        self.scroll.setWidget(self.holder)
        lay.addWidget(self.scroll, 1)

        btns = QHBoxLayout()
        self.b_open = QPushButton()
        self.b_path = QPushButton()
        self.b_hash = QPushButton()
        self.b_export = QPushButton()
        self.b_export.setObjectName("primary")
        for b in (self.b_open, self.b_path, self.b_hash):
            btns.addWidget(b)
        btns.addStretch(1)
        btns.addWidget(self.b_export)
        lay.addLayout(btns)

        self.b_open.clicked.connect(self._open)
        self.b_path.clicked.connect(self._copy_path)
        self.b_hash.clicked.connect(self._copy_hash)
        self.b_export.clicked.connect(self.export_requested.emit)
        self.retranslate()

    # ---- data ----------------------------------------------------------
    def set_result(self, res: ScanResult | None) -> None:
        self.result = res
        self.banner.set_state(res.verdict() if res else "idle")
        counts = res.counts() if res else {r: 0 for r in RISKS}
        for r, c in self.counters.items():
            c.set_value(counts.get(r, 0))
        self._rebuild_cards()
        self._update_summary()

    def _update_summary(self) -> None:
        if not self.result:
            self.summary.setText(tr("overview.no_scan"))
            return
        r = self.result
        self.summary.setText(tr("overview.summary", files=r.scanned_files, wl=r.whitelisted, err=len(r.errors)))

    def _rebuild_cards(self) -> None:
        self.cards.clear()
        self.selected = None
        while self.cards_lay.count():
            item = self.cards_lay.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        findings = self.result.findings if self.result else []
        if not findings:
            lb = QLabel(tr("overview.empty") if self.result else tr("overview.hint_select"))
            lb.setObjectName("muted")
            self.cards_lay.addWidget(lb)
        for i, f in enumerate(findings[:MAX_CARDS]):
            card = FindingCard(f)
            card.clicked.connect(self._select)
            self.cards.append(card)
            self.cards_lay.addWidget(card)
            if i < 14:                       # staggered fade-in for the first screenful only
                fade_in(card, 240, delay=i * 40)
        if len(findings) > MAX_CARDS:
            lb = QLabel(tr("overview.limit", n=MAX_CARDS))
            lb.setObjectName("muted")
            self.cards_lay.addWidget(lb)
        self.cards_lay.addStretch(1)

    # ---- actions -------------------------------------------------------
    def _select(self, card: FindingCard) -> None:
        if self.selected is not None:
            try:
                self.selected.set_selected(False)
            except RuntimeError:
                pass
        self.selected = card
        card.set_selected(True)

    def _need_selection(self) -> bool:
        if not self.selected:
            self.message.emit("!" + tr("toast.select_first"))
            return False
        return True

    def _open(self) -> None:
        if not self._need_selection():
            return
        p = self.selected.finding.path.split("!")[0]
        if open_folder(p):
            self.message.emit(tr("toast.opened"))
        else:
            self.message.emit("!" + tr("toast.no_path", p=p[:80]))

    def _copy_path(self) -> None:
        if self._need_selection():
            QApplication.clipboard().setText(self.selected.finding.path)
            self.message.emit(tr("msg.copied"))

    def _copy_hash(self) -> None:
        if not self._need_selection():
            return
        if self.selected.finding.sha256:
            QApplication.clipboard().setText(self.selected.finding.sha256)
            self.message.emit(tr("msg.copied"))
        else:
            self.message.emit("!" + tr("msg.no_hash"))

    def retranslate(self) -> None:
        self.log_title.setText(tr("overview.log_title"))
        self.b_open.setText(tr("btn.open_folder"))
        self.b_path.setText(tr("btn.copy_path"))
        self.b_hash.setText(tr("btn.copy_hash"))
        self.b_export.setText(tr("btn.export"))
        self.banner.retranslate()
        self._rebuild_cards()
        self._update_summary()
