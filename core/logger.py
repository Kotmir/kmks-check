"""Local application log (<config dir>/checker.log) - warnings from webhook, history, scanners."""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from .config import config_dir

_done = False


def setup() -> None:
    global _done
    if _done:
        return
    _done = True
    root = logging.getLogger("kotmir")
    root.setLevel(logging.INFO)
    try:
        h = RotatingFileHandler(config_dir() / "checker.log", maxBytes=512_000, backupCount=2, encoding="utf-8")
        h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        root.addHandler(h)
    except OSError:
        root.addHandler(logging.NullHandler())
