"""Local journal of scans made on this PC. Stored in <config dir>/history.json (atomic writes)."""
from __future__ import annotations

import json
import logging
import os
import threading
import uuid

from .config import config_dir
from .models import ScanResult

log = logging.getLogger("kotmir.history")
MAX_ENTRIES = 300
VERSION = 1
_lock = threading.Lock()


def path():
    return config_dir() / "history.json"


def load() -> list[dict]:
    """Newest last. Understands the legacy format (a bare list)."""
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as e:
        log.warning("history unreadable (%s) - starting a fresh journal", e)
        return []
    items = data.get("entries", []) if isinstance(data, dict) else data
    return [e for e in items if isinstance(e, dict)]


def _save(items: list[dict]) -> bool:
    p = path()
    tmp = p.with_suffix(".tmp")
    try:
        tmp.write_text(json.dumps({"version": VERSION, "entries": items[-MAX_ENTRIES:]}, ensure_ascii=False, indent=1),
                       encoding="utf-8")
        os.replace(tmp, p)           # atomic: a crash can never leave a half-written journal
        return True
    except OSError as e:
        log.warning("cannot write history: %s", e)
        return False


def add_entry(res: ScanResult) -> bool:
    with _lock:
        items = load()
        items.append({
            "id": uuid.uuid4().hex[:8], "ts": res.finished or res.started, "profile": res.profile,
            "target": res.target, "verdict": res.verdict(), "counts": res.counts(),
            "files": res.scanned_files, "archives": res.scanned_archives, "duration": round(res.duration, 1),
        })
        return _save(items)


def clear() -> bool:
    with _lock:
        return _save([])
