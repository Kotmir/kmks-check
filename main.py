"""KotMir Checker - entry point.  Run:  python main.py"""
from __future__ import annotations

import sys


def main() -> int:
    try:
        from PySide6.QtWidgets import QApplication
    except ImportError:
        print("PySide6 is not installed. Run:  pip install -r requirements.txt", file=sys.stderr)
        return 1
<<<<<<< HEAD
    from core import logger
    from core.config import APP_NAME, Settings
    logger.setup()
=======
    from core.config import APP_NAME, Settings
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    from ui.main_window import MainWindow
    from ui.theme import QSS

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyleSheet(QSS)
    from PySide6.QtGui import QIcon
    from core.config import ROOT
    ico = ROOT / "icon.ico"
    if ico.exists():
        app.setWindowIcon(QIcon(str(ico)))
    win = MainWindow(Settings())
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
