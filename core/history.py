"""Local journal of scans made on this PC (config dir / history.json)."""
from __future__ import annotations

import json

from .config import config_dir
from .models import ScanResult

MAX_ENTRIES = 200


def _path():
    return config_dir() / "history.json"


def load() -> list[dict]:
    try:
        data = json.loads(_path().read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def add_entry(res: ScanResult) -> None:
    items = load()
    items.append({"ts": res.finished, "profile": res.profile, "verdict": res.verdict(),
                  "counts": res.counts(), "files": res.scanned_files})
    try:
        _path().write_text(json.dumps(items[-MAX_ENTRIES:], ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass


def clear() -> None:
    try:
        _path().unlink(missing_ok=True)
    except OSError:
        pass
