"""Background worker: scanning never runs on the GUI thread."""
from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from core.engine import ScanEngine


class ScanWorker(QThread):
    progress = Signal(int, str)
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, engine: ScanEngine, profile: str, only: tuple[str, ...] | None = None,
                 save_history: bool = True) -> None:
        super().__init__()
        self.engine = engine
        self.profile = profile
        self.only = only
        self.save_history = save_history

    def cancel(self) -> None:
        self.engine.cancel()

    def run(self) -> None:  # executed in the worker thread
        try:
            res = self.engine.run(self.profile, progress=lambda p, t: self.progress.emit(p, t),
                                  only=self.only, save_history=self.save_history)
            self.done.emit(res)
        except Exception as e:  # last resort - report instead of crashing the app
            self.failed.emit(f"{type(e).__name__}: {e}")
