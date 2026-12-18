"""Small cross-platform helpers (read-only, nothing here modifies the system)."""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import webbrowser
from pathlib import Path

IS_WIN = os.name == "nt"
IS_MAC = sys.platform == "darwin"


def sha256_file(path: str | Path, limit: int = 300 * 1024 * 1024) -> str:
    """SHA-256 of a file; empty string if too big / unreadable."""
    try:
        p = Path(path)
        if p.stat().st_size > limit:
            return ""
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return ""


def open_folder(path: str) -> bool:
    """Open the folder containing *path* in the OS file manager."""
    try:
        p = Path(path)
        target = p if p.is_dir() else p.parent
        if not target.exists():
            return False
        if IS_WIN:
            if p.is_file():
                subprocess.Popen(["explorer", "/select,", str(p)])
            else:
                os.startfile(str(target))  # type: ignore[attr-defined]
        elif IS_MAC:
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
        return True
    except Exception:
        return False


def open_url(url: str) -> None:
    webbrowser.open(url)


def copy_to_temp(path: str | Path) -> Path | None:
    """Copy a (possibly locked / in-use) database to a temp file. Returns None on failure."""
    try:
        d = Path(tempfile.mkdtemp(prefix="kmchk_"))
        dst = d / Path(path).name
        shutil.copy2(path, dst)
        for suffix in ("-wal", "-shm"):
            side = Path(str(path) + suffix)
            if side.exists():
                try:
                    shutil.copy2(side, Path(str(dst) + suffix))
                except OSError:
                    pass
        return dst
    except OSError:
        return None


def cleanup_temp(path: Path | None) -> None:
    if path is not None:
        shutil.rmtree(path.parent, ignore_errors=True)


def filetime_to_ts(ft: int) -> float:
    """Windows FILETIME (100ns since 1601) -> unix timestamp."""
    return ft / 10_000_000 - 11644473600


def chrome_time_to_ts(t: int) -> float:
    """Chromium time (µs since 1601) -> unix timestamp."""
    return t / 1_000_000 - 11644473600 if t else 0.0


def env_path(name: str) -> Path | None:
    v = os.environ.get(name)
    return Path(v) if v else None


def run_cmd(args: list[str], timeout: int = 15) -> str:
    """Run a read-only command, return stdout ('' on any error)."""
    try:
        kwargs = {}
        if IS_WIN:
            kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           errors="replace", **kwargs)
        return r.stdout or ""
    except Exception:
        return ""
