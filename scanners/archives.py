"""Downloads / Desktop / custom folder: suspicious files and archives (ZIP / RAR / 7z)."""
from __future__ import annotations

import os
import zipfile
from pathlib import Path

from .base import ScanContext
<<<<<<< HEAD
from core import jar_analyzer
from .minecraft import check_file, emit_module_report, inspect_jar
=======
from .minecraft import check_file, inspect_jar
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
from .paths import user_folders

ARCHIVE_EXT = (".zip", ".rar", ".7z", ".mrpack")
INTERESTING_EXT = (".jar", ".exe", ".dll", ".bat", ".cmd", ".ps1", ".msi", ".lnk") + ARCHIVE_EXT
MAX_ENTRIES = 20000


def list_archive(ctx: ScanContext, path: Path) -> list[str]:
    ext = path.suffix.lower()
    try:
        if ext in (".zip", ".mrpack", ".jar"):
            with zipfile.ZipFile(path) as z:
                return [i.filename for i in z.infolist()[:MAX_ENTRIES]]
        if ext == ".rar":
            try:
                import rarfile  # type: ignore
            except ImportError:
                ctx.error(f"RAR not inspected (pip install rarfile + unrar): {path.name}")
                return []
            with rarfile.RarFile(str(path)) as r:
                return [i.filename for i in r.infolist()[:MAX_ENTRIES]]
        if ext == ".7z":
            try:
                import py7zr  # type: ignore
            except ImportError:
                ctx.error(f"7z not inspected (pip install py7zr): {path.name}")
                return []
            with py7zr.SevenZipFile(str(path)) as s:
                return list(s.getnames())[:MAX_ENTRIES]
    except zipfile.BadZipFile:
        ctx.error(f"Broken archive: {path}")
    except PermissionError:
        ctx.error(f"Permission denied: {path}")
    except Exception as e:  # corrupted / encrypted / unsupported
        ctx.error(f"{path.name}: {type(e).__name__}: {e}")
    return []


def scan_archive(ctx: ScanContext, path: Path, label: str, sha: str = "") -> None:
<<<<<<< HEAD
    """Archive contents are matched by name only and aggregated into one finding per rule per archive."""
    names = [n for n in list_archive(ctx, path) if not n.endswith("/")]
    if not names:
        return
    ctx.result.scanned_archives += 1
    norm = [n.replace("\\", "/") for n in names]
    basenames = sorted({Path(n).name for n in norm})
    dirs = sorted({"/".join(n.split("/")[:k]) for n in norm for k in range(1, min(len(n.split("/")), 5))})
    wl = (path.name,)
    if any(n.endswith(".class") for n in norm):
        rep = jar_analyzer.analyse_names(norm, None, str(path))
        emit_module_report(ctx, rep, path, label, sha)
    ctx.check_aggregated({"filename": basenames, "entry": norm, "package": dirs}, kind="archive",
                         value=path.name, path=str(path), sha256=sha, source=label, whitelist_texts=wl)
=======
    names = list_archive(ctx, path)
    for n in names:
        if n.endswith("/"):
            continue
        base = Path(n.replace("\\", "/")).name
        ctx.check("entry", n, kind="archive", value=base, path=f"{path}!{n}", sha256=sha, source=label,
                  whitelist_texts=(path.name, base))
        ctx.check("filename", base, kind="archive", value=base, path=f"{path}!{n}", sha256=sha, source=label)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def scan_folder(ctx: ScanContext, root: Path, label: str, max_depth: int, deep_jars: bool) -> None:
    ctx.progress(f"{label}: {root}")
    root_depth = len(root.parts)
    try:
        for dirpath, dirnames, filenames in os.walk(root, onerror=lambda e: None):
            ctx.check_cancel()
            dp = Path(dirpath)
            if len(dp.parts) - root_depth >= max_depth:
                dirnames[:] = []
            dirnames[:] = [d for d in dirnames if d not in ("node_modules", ".git", "AppData", "Windows")]
            for fn in filenames:
                low = fn.lower()
                if not low.endswith(INTERESTING_EXT):
                    continue
                fp = dp / fn
                if low.endswith(".lnk"):
                    ctx.check("filename", fn, kind="file", value=fn, path=str(fp), source=label)
                    continue
                check_file(ctx, fp, label, deep=False)
                if low.endswith(ARCHIVE_EXT):
                    scan_archive(ctx, fp, label)
                elif low.endswith(".jar") and deep_jars:
                    inspect_jar(ctx, fp, label)
    except PermissionError:
        ctx.error(f"Permission denied: {root}")
    except OSError as e:
        ctx.error(f"{root}: {e}")


def run(ctx: ScanContext) -> None:
    if ctx.profile == "quick":
        folders = [p for p in user_folders() if p.name == "Downloads"]
        depth = 1
    else:
        folders = user_folders()
        depth = 3
    if ctx.custom_dir:
        cd = Path(ctx.custom_dir)
        if cd.is_dir():
            folders = [cd]
            depth = 8 if ctx.profile == "custom" else depth
        else:
            ctx.error(f"Custom folder not found: {ctx.custom_dir}")
    for f in folders:
        ctx.check_cancel()
        scan_folder(ctx, f, f.name, depth, deep_jars=ctx.profile != "quick")
