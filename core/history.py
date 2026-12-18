<<<<<<< HEAD
"""Local journal of scans made on this PC. Stored in <config dir>/history.json (atomic writes)."""
from __future__ import annotations

import json
import logging
import os
import threading
import uuid
=======
"""Local journal of scans made on this PC (config dir / history.json)."""
from __future__ import annotations

import json
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

from .config import config_dir
from .models import ScanResult

<<<<<<< HEAD
log = logging.getLogger("kotmir.history")
MAX_ENTRIES = 300
VERSION = 1
_lock = threading.Lock()


def path():
=======
MAX_ENTRIES = 200


def _path():
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    return config_dir() / "history.json"


def load() -> list[dict]:
<<<<<<< HEAD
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
=======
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
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
