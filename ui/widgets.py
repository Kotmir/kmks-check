<<<<<<< HEAD
"""Reusable widgets: smooth buttons, animated progress/counters, verdict banner, finding cards, toast."""
from __future__ import annotations

from PySide6.QtCore import (QEasingCurve, QPropertyAnimation, QRectF, QSize, Qt, QTimer, QVariantAnimation, Signal)
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import (QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QProgressBar,
                               QPushButton as _QPushButton, QVBoxLayout, QWidget)
=======
"""Reusable widgets: risk badges, counters, verdict banner, finding cards."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

from core.i18n import i18n, tr
from core.models import Finding
from . import theme


<<<<<<< HEAD
# ------------------------------------------------------------------ helpers
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
def style_polish(w: QWidget) -> None:
    w.style().unpolish(w)
    w.style().polish(w)


<<<<<<< HEAD
def mix(a: QColor, b: QColor, t: float) -> QColor:
    t = max(0.0, min(1.0, t))
    return QColor(int(a.red() + (b.red() - a.red()) * t), int(a.green() + (b.green() - a.green()) * t),
                  int(a.blue() + (b.blue() - a.blue()) * t), int(a.alpha() + (b.alpha() - a.alpha()) * t))


def fade_in(widget: QWidget, ms: int = 220, delay: int = 0) -> None:
    """Fade a widget in. The temporary opacity effect is removed afterwards (keeps text crisp, avoids effect clashes)."""
    def start() -> None:
        try:
            eff = QGraphicsOpacityEffect(widget)
            eff.setOpacity(0.0)
            widget.setGraphicsEffect(eff)
            anim = QPropertyAnimation(eff, b"opacity", widget)
            anim.setDuration(ms)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.finished.connect(lambda: widget.setGraphicsEffect(None))
            widget._fade_anim = anim  # keep a reference
            anim.start()
        except RuntimeError:   # widget was deleted meanwhile
            pass
    if delay:
        QTimer.singleShot(delay, start)
    else:
        start()


def fade_out_hide(widget: QWidget, ms: int = 160) -> None:
    try:
        eff = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(eff)
        anim = QPropertyAnimation(eff, b"opacity", widget)
        anim.setDuration(ms)
        anim.setStartValue(1.0)
        anim.setEndValue(0.0)

        def done() -> None:
            widget.setVisible(False)
            widget.setGraphicsEffect(None)
        anim.finished.connect(done)
        widget._fade_anim = anim
        anim.start()
    except RuntimeError:
        pass


# ------------------------------------------------------------------ buttons
class SmoothButton(_QPushButton):
    """Self-painted button with eased hover / press transitions.

    Variant is taken from objectName(): "primary" | "danger" | "lang" | anything else = secondary.
    """

    def __init__(self, text: str = "", parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self._t = 0.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(170)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._on_anim)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setMinimumHeight(34)
        self.toggled.connect(lambda _c: self.update())

    # --- animation
    def _go(self, end: float) -> None:
        self._anim.stop()
        self._anim.setStartValue(float(self._t))
        self._anim.setEndValue(float(end))
        self._anim.start()

    def _on_anim(self, v) -> None:
        self._t = float(v)
        self.update()

    def enterEvent(self, ev) -> None:  # noqa: N802
        if self.isEnabled():
            self._go(1.0)
        super().enterEvent(ev)

    def leaveEvent(self, ev) -> None:  # noqa: N802
        self._go(0.0)
        super().leaveEvent(ev)

    # --- geometry
    def sizeHint(self) -> QSize:  # noqa: N802
        fm = QFontMetrics(self.font())
        return QSize(fm.horizontalAdvance(self.text()) + 36, max(34, fm.height() + 16))

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return self.sizeHint()

    # --- painting
    def _palette(self) -> tuple[QColor, QColor, QColor, QColor, QColor, QColor]:
        """(bg, bg_hover, border, border_hover, text, text_hover)"""
        v = self.objectName()
        C = QColor
        if v == "primary":
            return C(theme.LIME), C("#7dff63"), C(theme.LIME), C("#b6ff9e"), C("#031004"), C("#031004")
        if v == "danger":
            return C(theme.CARD), C("#2a1313"), C("#7a2c2c"), C("#ff4d4d"), C("#ff7b7b"), C("#ff4d4d")
        if v == "lang" and self.isChecked():
            return C(theme.LIME), C(theme.LIME2), C(theme.LIME), C(theme.LIME2), C("#031004"), C("#031004")
        return C(theme.CARD), C("#1a2c20"), C(theme.BORDER), C(theme.LIME), C(theme.TEXT), C(theme.LIME)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        bg, bgh, bd, bdh, tx, txh = self._palette()
        t = self._t if self.isEnabled() else 0.0
        down = self.isDown() and self.isEnabled()
        bgc, bdc, txc = mix(bg, bgh, t), mix(bd, bdh, t), mix(tx, txh, t)
        if down:
            bgc = mix(bgc, QColor("#000000"), 0.18)
        if not self.isEnabled():
            bgc, bdc, txc = QColor("#0f1712"), QColor("#1d3a22"), QColor("#4d6b49")
        r = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        if down:
            r.translate(0, 1)
        # soft glow ring that fades in on hover
        if t > 0.01 and self.isEnabled():
            glow = QColor(bdh)
            glow.setAlpha(int(70 * t))
            p.setPen(QPen(glow, 3))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(r.adjusted(-1, -1, 1, 1), 10, 10)
        p.setPen(QPen(bdc, 1.2))
        p.setBrush(bgc)
        p.drawRoundedRect(r, 9, 9)
        f = self.font()
        f.setBold(self.objectName() in ("primary", "lang"))
        p.setFont(f)
        p.setPen(txc)
        p.drawText(r, int(Qt.AlignmentFlag.AlignCenter), self.text())
        p.end()


QPushButton = SmoothButton   # drop-in replacement used by the tabs


# ------------------------------------------------------------------ progress / counters
class AnimatedProgress(QProgressBar):
    """Progress bar that glides to its target instead of jumping."""

    def __init__(self) -> None:
        super().__init__()
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(350)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(lambda v: self.setValue(int(v)))

    def glide_to(self, target: int, instant: bool = False) -> None:
        self._anim.stop()
        if instant:
            self.setValue(int(target))
            return
        self._anim.setStartValue(int(self.value()))
        self._anim.setEndValue(int(target))
        self._anim.start()
=======
def make_badge(text: str, color: str, dark_text: bool = True) -> QLabel:
    lb = QLabel(text)
    fg = "#050a06" if dark_text else theme.TEXT
    lb.setStyleSheet(
        f"background:{color}; color:{fg}; border-radius:6px; padding:2px 9px; font-weight:700; font-size:11px;")
    lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return lb


def risk_badge(risk: str) -> QLabel:
    return make_badge(risk, theme.RISK_COLORS.get(risk, theme.MUTED))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


class CounterBadge(QFrame):
    def __init__(self, risk: str) -> None:
        super().__init__()
        self.risk = risk
<<<<<<< HEAD
        self._shown = 0
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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
<<<<<<< HEAD
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(550)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(lambda v: self.num.setText(str(int(v))))

    def set_value(self, n: int, animate: bool = True) -> None:
        self._anim.stop()
        if not animate or n == self._shown:
            self.num.setText(str(n))
        else:
            self._anim.setStartValue(self._shown)
            self._anim.setEndValue(int(n))
            self._anim.start()
        self._shown = n
=======

    def set_value(self, n: int) -> None:
        self.num.setText(str(n))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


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
<<<<<<< HEAD
        self._color = QColor(theme.MUTED)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(450)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._tint)
        self._apply_color(QColor(theme.MUTED))
        self.retranslate()

    def _apply_color(self, c: QColor) -> None:
        name = c.name()
        self.setStyleSheet(f"QFrame#panel{{border:1px solid {name}; border-radius:12px; background:{theme.CARD};}}")
        self.title.setStyleSheet(f"font-size:30px; font-weight:800; color:{name}; letter-spacing:2px;")

    def _tint(self, v) -> None:
        self._apply_color(v)

    def set_state(self, state: str) -> None:
        old = self.state
        self.state = state
        target = QColor(theme.VERDICT_COLORS.get(state, theme.MUTED))
        self.retranslate()
        if state != "idle":
            theme.glow(self, target.name(), 26)
        else:
            self.setGraphicsEffect(None)
        if old != state:
            self._anim.stop()
            self._anim.setStartValue(self._color)      # colour cross-fade between verdicts
            self._anim.setEndValue(target)
            self._anim.start()
            fade_in(self.title, 380)
        self._color = target
=======
        self.set_state("idle")

    def set_state(self, state: str) -> None:
        self.state = state
        color = theme.VERDICT_COLORS.get(state, theme.MUTED)
        self.setStyleSheet(f"QFrame#panel{{border:1px solid {color}; border-radius:12px; background:{theme.CARD};}}")
        self.title.setStyleSheet(f"font-size:30px; font-weight:800; color:{color}; letter-spacing:2px;")
        theme.glow(self, color, 28) if state != "idle" else self.setGraphicsEffect(None)
        self.retranslate()
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def retranslate(self) -> None:
        self.title.setText(tr(f"verdict.{self.state}"))
        self.text.setText(tr(f"verdict.{self.state}.text"))


<<<<<<< HEAD
# ------------------------------------------------------------------ finding card
def _esc(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def make_badge(text: str, color: str) -> QLabel:
    lb = QLabel(text)
    lb.setStyleSheet(f"background:{color}; color:#050a06; border-radius:6px; padding:2px 9px; font-weight:700; font-size:11px;")
    lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return lb


def risk_badge(risk: str) -> QLabel:
    return make_badge(risk, theme.RISK_COLORS.get(risk, theme.MUTED))


=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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
<<<<<<< HEAD
        if finding.count > 1:
            top.addWidget(make_badge(tr("overview.count", n=finding.count), theme.BORDER))
        if finding.context:
            ctx = QLabel(tr(f"jarctx.{finding.context}"))
            ctx.setObjectName("muted")
            top.addWidget(ctx)
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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
<<<<<<< HEAD
        if finding.samples:
            more = finding.count - len(finding.samples)
            txt = f"{tr('overview.samples')}: " + ", ".join(finding.samples[:5])
            if more > 0:
                txt += f" … {tr('overview.more_samples', n=more)}"
            smp = QLabel(txt)
            smp.setObjectName("path")
            smp.setWordWrap(True)
            lay.addWidget(smp)
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        if finding.sha256:
            h = QLabel(f"SHA-256: {finding.sha256}")
            h.setObjectName("path")
            h.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            lay.addWidget(h)

    def set_selected(self, on: bool) -> None:
        self.setProperty("selected", on)
        style_polish(self)

<<<<<<< HEAD
    def mousePressEvent(self, ev) -> None:  # noqa: N802
=======
    def mousePressEvent(self, ev) -> None:  # noqa: N802 (Qt API)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        self.clicked.emit(self)
        super().mousePressEvent(ev)


<<<<<<< HEAD
# ------------------------------------------------------------------ toast
class Toast(QLabel):
    """Non-blocking notification pinned to the bottom centre of its parent window."""

    COLORS = {"info": theme.LIME, "ok": theme.GREEN, "warn": "#FF9F0A", "error": "#FF4D4D"}

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setVisible(False)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWordWrap(True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._hide)
        self._eff = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._eff)
        self._anim = QPropertyAnimation(self._eff, b"opacity", self)
        self._anim.setDuration(220)
        self._hiding = False
        self._anim.finished.connect(self._after)

    def show_message(self, text: str, kind: str = "info", ms: int = 2800) -> None:
        color = self.COLORS.get(kind, theme.LIME)
        self.setStyleSheet(f"background:{theme.CARD}; color:{theme.TEXT}; border:1px solid {color}; border-radius:10px; "
                           f"padding:10px 18px; font-size:13px;")
        self.setText(text)
        self._reposition()
        self._hiding = False
        self.setVisible(True)
        self.raise_()
        self._anim.stop()
        self._anim.setStartValue(float(self._eff.opacity()))
        self._anim.setEndValue(1.0)
        self._anim.start()
        self._timer.start(ms)

    def _reposition(self) -> None:
        par = self.parentWidget()
        if par is None:
            return
        w = min(max(260, par.width() - 80), 640)
        self.setFixedWidth(w)
        self.adjustSize()
        self.move((par.width() - self.width()) // 2, par.height() - self.height() - 52)

    def _hide(self) -> None:
        self._hiding = True
        self._anim.stop()
        self._anim.setStartValue(float(self._eff.opacity()))
        self._anim.setEndValue(0.0)
        self._anim.start()

    def _after(self) -> None:
        if self._hiding:
            self.setVisible(False)
=======
def _esc(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
