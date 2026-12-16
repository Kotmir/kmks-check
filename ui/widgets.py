"""Reusable widgets: risk badges, counters, verdict banner, finding cards."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.i18n import i18n, tr
from core.models import Finding
from . import theme


def style_polish(w: QWidget) -> None:
    w.style().unpolish(w)
    w.style().polish(w)


def make_badge(text: str, color: str, dark_text: bool = True) -> QLabel:
    lb = QLabel(text)
    fg = "#050a06" if dark_text else theme.TEXT
    lb.setStyleSheet(
        f"background:{color}; color:{fg}; border-radius:6px; padding:2px 9px; font-weight:700; font-size:11px;")
    lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return lb


def risk_badge(risk: str) -> QLabel:
    return make_badge(risk, theme.RISK_COLORS.get(risk, theme.MUTED))


class CounterBadge(QFrame):
    def __init__(self, risk: str) -> None:
        super().__init__()
        self.risk = risk
        self.setObjectName("panel")
        color = theme.RISK_COLORS[risk]
        self.setStyleSheet(f"QFrame#panel{{border:1px solid {color}; border-radius:10px;}}")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 8, 14, 8)
        lay.setSpacing(0)
        self.num = QLabel("0")
        self.num.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.num.setStyleSheet(f"font-size:26px; font-weight:800; color:{color}; font-family:{theme.MONO};")
        self.name = QLabel(risk)
        self.name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name.setStyleSheet(f"color:{color}; font-weight:700; font-size:11px; letter-spacing:1px;")
        lay.addWidget(self.num)
        lay.addWidget(self.name)

    def set_value(self, n: int) -> None:
        self.num.setText(str(n))


class VerdictBanner(QFrame):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("panel")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 14, 20, 14)
        self.title = QLabel()
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.text.setObjectName("muted")
        lay.addWidget(self.title)
        lay.addWidget(self.text)
        self.state = "idle"
        self.set_state("idle")

    def set_state(self, state: str) -> None:
        self.state = state
        color = theme.VERDICT_COLORS.get(state, theme.MUTED)
        self.setStyleSheet(f"QFrame#panel{{border:1px solid {color}; border-radius:12px; background:{theme.CARD};}}")
        self.title.setStyleSheet(f"font-size:30px; font-weight:800; color:{color}; letter-spacing:2px;")
        theme.glow(self, color, 28) if state != "idle" else self.setGraphicsEffect(None)
        self.retranslate()

    def retranslate(self) -> None:
        self.title.setText(tr(f"verdict.{self.state}"))
        self.text.setText(tr(f"verdict.{self.state}.text"))


class FindingCard(QFrame):
    clicked = Signal(object)

    def __init__(self, finding: Finding) -> None:
        super().__init__()
        self.finding = finding
        self.setObjectName("card")
        self.setProperty("selected", False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(5)

        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(risk_badge(finding.risk))
        kind = QLabel(tr(f"kind.{finding.kind}"))
        kind.setStyleSheet("font-weight:700;")
        top.addWidget(kind)
        val = QLabel(finding.value)
        val.setObjectName("monoBadge")
        val.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top.addWidget(val)
        top.addStretch(1)
        src = QLabel(finding.source)
        src.setObjectName("muted")
        top.addWidget(src)
        lay.addLayout(top)

        path = QLabel(finding.path)
        path.setObjectName("path")
        path.setWordWrap(True)
        path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lay.addWidget(path)

        why = QLabel(
            f"<b>{tr('overview.why')}:</b> {_esc(i18n.pick(finding.desc, finding.rule_name))} "
            f"<span style='color:{theme.MUTED}'>({tr('overview.matched')}: "
            f"<span style='font-family:Consolas,monospace;color:{theme.LIME2}'>{_esc(finding.matched)}</span> · "
            f"{tr('target.' + finding.target)} · {tr('overview.rule')}: "
            f"<span style='font-family:Consolas,monospace'>{_esc(finding.rule_id)}</span>)</span>")
        why.setTextFormat(Qt.TextFormat.RichText)
        why.setWordWrap(True)
        lay.addWidget(why)
        if finding.sha256:
            h = QLabel(f"SHA-256: {finding.sha256}")
            h.setObjectName("path")
            h.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            lay.addWidget(h)

    def set_selected(self, on: bool) -> None:
        self.setProperty("selected", on)
        style_polish(self)

    def mousePressEvent(self, ev) -> None:  # noqa: N802 (Qt API)
        self.clicked.emit(self)
        super().mousePressEvent(ev)


def _esc(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
