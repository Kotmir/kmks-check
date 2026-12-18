"""Lime theme: graphite/black background, neon-lime accents with soft glow."""
from __future__ import annotations

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QWidget

<<<<<<< HEAD
BG = "#070B08"
BG2 = "#0D140F"
CARD = "#121B15"
BORDER = "#2b5a2f"
LIME = "#39FF14"
LIME2 = "#A3FF12"
GREEN = "#22C55E"
=======
BG = "#090D0A"
BG2 = "#0F1611"
CARD = "#141E17"
BORDER = "#2b5a2f"
LIME = "#39FF14"
LIME2 = "#A3FF12"
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
TEXT = "#D7F5CF"
MUTED = "#7fae78"
MONO = "'JetBrains Mono','Cascadia Mono','Consolas','DejaVu Sans Mono',monospace"

RISK_COLORS = {"HIGH": "#FF4D4D", "MEDIUM": "#FF9F0A", "LOW": "#FFD60A", "INFO": "#4fae5e"}
VERDICT_COLORS = {"idle": MUTED, "clean": LIME, "warning": "#FFD60A", "detected": "#FF4D4D"}
<<<<<<< HEAD
STATUS_COLORS = {"ok": GREEN, "warn": "#FF9F0A", "info": "#4fae5e", "na": MUTED}
=======
STATUS_COLORS = {"ok": LIME, "warn": "#FF9F0A", "info": "#4fae5e", "na": MUTED}
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
ACTION_COLORS = {"created": LIME, "executed": "#FFD60A", "moved": "#5ec8ff", "deleted": "#FF4D4D", "plugged": "#d58cff"}


def glow(widget: QWidget, color: str = LIME, blur: int = 22) -> None:
    eff = QGraphicsDropShadowEffect(widget)
    eff.setBlurRadius(blur)
    eff.setOffset(0, 0)
    c = QColor(color)
    c.setAlpha(150)
    eff.setColor(c)
    widget.setGraphicsEffect(eff)


QSS = f"""
* {{ color: {TEXT}; font-family: 'Segoe UI','Inter','Noto Sans',sans-serif; font-size: 13px; }}
QMainWindow, QDialog, QWidget#root {{ background: {BG}; }}
QWidget {{ background: transparent; }}
QToolTip {{ background: {CARD}; color: {LIME}; border: 1px solid {LIME}; padding: 4px; }}

QFrame#header {{ background: {BG2}; border: 1px solid {BORDER}; border-radius: 12px; }}
QFrame#card {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 10px; }}
QFrame#card[selected="true"] {{ border: 1px solid {LIME}; background: #182a1c; }}
QFrame#panel {{ background: {BG2}; border: 1px solid {BORDER}; border-radius: 10px; }}

QLabel#title {{ color: {LIME}; font-size: 20px; font-weight: 700; }}
QLabel#subtitle, QLabel#muted {{ color: {MUTED}; }}
QLabel#section {{ color: {LIME2}; font-size: 14px; font-weight: 700; }}
QLabel#mono, QLabel#monoBadge {{ font-family: {MONO}; }}
QLabel#monoBadge {{ background: #0b130d; border: 1px solid {BORDER}; border-radius: 6px; padding: 1px 7px; color: {LIME2}; }}
QLabel#path {{ font-family: {MONO}; font-size: 11px; color: #9bc793; }}

QPushButton {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; padding: 7px 14px; }}
QPushButton:hover {{ border-color: {LIME}; color: {LIME}; }}
QPushButton:pressed {{ background: #1c3322; }}
QPushButton:disabled {{ color: #4d6b49; border-color: #1d3a22; }}
QPushButton#primary {{ background: {LIME}; color: #031004; font-weight: 700; border: 1px solid {LIME}; }}
QPushButton#primary:hover {{ background: {LIME2}; color: #031004; }}
QPushButton#danger {{ border-color: #FF4D4D; color: #FF4D4D; }}
QPushButton#lang {{ padding: 5px 12px; font-weight: 700; }}
QPushButton#lang:checked {{ background: {LIME}; color: #031004; border-color: {LIME}; }}

QTabWidget::pane {{ border: 1px solid {BORDER}; border-radius: 10px; background: {BG2}; top: -1px; }}
QTabBar::tab {{ background: transparent; padding: 9px 18px; margin-right: 4px; border: 1px solid transparent;
               border-top-left-radius: 8px; border-top-right-radius: 8px; color: {MUTED}; }}
QTabBar::tab:hover {{ color: {TEXT}; }}
QTabBar::tab:selected {{ color: {LIME}; background: {CARD}; border: 1px solid {LIME}; border-bottom: 2px solid {LIME}; font-weight: 700; }}

QLineEdit, QComboBox, QTextEdit, QPlainTextEdit {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; padding: 6px 8px;
                                                  selection-background-color: {LIME}; selection-color: #031004; }}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{ border-color: {LIME}; }}
QTextEdit, QPlainTextEdit {{ font-family: {MONO}; font-size: 12px; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ background: {CARD}; border: 1px solid {LIME}; selection-background-color: {LIME}; selection-color: #031004; }}

QTableWidget, QListWidget {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; gridline-color: #1d3a22;
                            alternate-background-color: #101a13; selection-background-color: #1f4a26; selection-color: {LIME}; }}
QTableWidget {{ font-family: {MONO}; font-size: 12px; }}
QHeaderView::section {{ background: {BG2}; color: {LIME2}; border: none; border-bottom: 1px solid {BORDER}; padding: 6px; font-weight: 700; }}
QTableCornerButton::section {{ background: {BG2}; border: none; }}

QProgressBar {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 7px; height: 14px; text-align: center; color: {TEXT}; }}
QProgressBar::chunk {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {LIME2}, stop:1 {LIME}); border-radius: 6px; }}

<<<<<<< HEAD
QSpinBox {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 8px; padding: 5px 8px; }}
QSpinBox:focus {{ border-color: {LIME}; }}
QMessageBox {{ background: {BG2}; }}
QCheckBox {{ spacing: 8px; }}
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {BORDER}; border-radius: 4px; background: {CARD}; }}
QCheckBox::indicator:checked {{ background: {LIME}; border-color: {LIME}; }}

QScrollBar:vertical {{ background: transparent; width: 11px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #2b5a2f; border-radius: 5px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {LIME}; }}
QScrollBar:horizontal {{ background: transparent; height: 11px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #2b5a2f; border-radius: 5px; min-width: 28px; }}
QScrollBar::handle:horizontal:hover {{ background: {LIME}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollArea {{ border: none; }}
a {{ color: {LIME}; }}
"""
