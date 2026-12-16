"""File / device event timeline built from OS artefacts that are readable without any bypass:
recent files, Windows Prefetch + Recent items, Recycle Bin / Trash, USB history (registry / sysfs).
Anything that needs admin rights or is missing is reported as 'unavailable' and the scan continues.
"""
from __future__ import annotations

import os
import struct
import time
from pathlib import Path

from core.utils import IS_WIN, filetime_to_ts
from .base import ScanContext
from .paths import APPDATA, HOME, minecraft_roots, user_folders

MAX_CREATED = 1500
EXEC_EXT = (".exe", ".jar", ".bat", ".cmd", ".msi", ".ps1", ".dll")


def _event_to_findings(ctx: ScanContext, action: str, path: str, source: str) -> None:
    """Re-use the rule engine on file names seen in the timeline (e.g. a deleted 'vape.jar')."""
    name = Path(path.replace("\\", "/")).name
    if not name:
        return
    ctx.check("filename", name, kind="event", value=name, path=path, source=f"{action}: {source}")


def created_files(ctx: ScanContext) -> None:
    cutoff = time.time() - ctx.recent_days * 86400
    folders = [p for _, p in minecraft_roots()] + user_folders()
    if ctx.custom_dir and Path(ctx.custom_dir).is_dir():
        folders.append(Path(ctx.custom_dir))
    n = 0
    for root in folders:
        depth0 = len(root.parts)
        try:
            for dp, dns, fns in os.walk(root, onerror=lambda e: None):
                ctx.check_cancel()
                if len(Path(dp).parts) - depth0 >= 3:
                    dns[:] = []
                dns[:] = [d for d in dns if d.lower() not in ("assets", "libraries", "logs", "runtime", "node_modules", ".git")]
                for fn in fns:
                    if not fn.lower().endswith(EXEC_EXT + (".zip", ".rar", ".7z", ".mrpack")):
                        continue
                    fp = Path(dp) / fn
                    try:
                        st = fp.stat()
                    except OSError:
                        continue
                    birth = getattr(st, "st_birthtime", None) or (st.st_ctime if IS_WIN else st.st_mtime)
                    if birth >= cutoff:
                        ctx.add_event("created", str(fp), birth, source="filesystem")
                        n += 1
                        # copied/moved heuristic: creation much newer than last modification
                        if IS_WIN and birth - st.st_mtime > 120:
                            ctx.add_event("moved", str(fp), birth, source="heuristic",
                                          note="created later than last modified (copied/moved)")
                        if n >= MAX_CREATED:
                            return
        except PermissionError:
            ctx.error(f"Permission denied: {root}")
        except OSError as e:
            ctx.error(f"{root}: {e}")


def windows_prefetch_recent(ctx: ScanContext) -> None:
    pf = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Prefetch"
    try:
        entries = list(pf.glob("*.pf"))
        for f in entries:
            ctx.check_cancel()
            name = f.name.rsplit("-", 1)[0]           # NAME.EXE-HASH.pf
            ts = f.stat().st_mtime
            ctx.add_event("executed", name, ts, source="Prefetch")
            _event_to_findings(ctx, "executed", name, "Prefetch")
        if not entries:
            ctx.error("Prefetch is empty or disabled (service SysMain stopped?)")
    except PermissionError:
        ctx.error("Prefetch unavailable: administrator rights required")
    except OSError as e:
        ctx.error(f"Prefetch unavailable: {e}")

    recent = APPDATA / "Microsoft/Windows/Recent"
    try:
        for f in recent.glob("*.lnk"):
            ctx.check_cancel()
            target_name = f.name[:-4]
            if target_name.lower().endswith(EXEC_EXT):
                ctx.add_event("executed", target_name, f.stat().st_mtime, source="Recent")
                _event_to_findings(ctx, "executed", target_name, "Recent")
    except OSError as e:
        ctx.error(f"Recent items unavailable: {e}")


def windows_recycle_bin(ctx: ScanContext) -> None:
    root = Path(os.environ.get("SystemDrive", "C:") + "\\") / "$Recycle.Bin"
    try:
        for sid in root.iterdir():
            try:
                for f in sid.glob("$I*"):
                    ctx.check_cancel()
                    data = f.read_bytes()
                    if len(data) < 24:
                        continue
                    version = struct.unpack_from("<q", data, 0)[0]
                    ft = struct.unpack_from("<q", data, 16)[0]
                    if version == 2:
                        ln = struct.unpack_from("<i", data, 24)[0]
                        path = data[28:28 + ln * 2].decode("utf-16le", "replace").rstrip("\0")
                    else:
                        path = data[24:].decode("utf-16le", "replace").split("\0")[0]
                    ts = filetime_to_ts(ft)
                    ctx.add_event("deleted", path, ts, source="Recycle Bin")
                    _event_to_findings(ctx, "deleted", path, "Recycle Bin")
            except PermissionError:
                continue  # other users' bins
    except PermissionError:
        ctx.error("Recycle Bin unavailable: access denied")
    except OSError as e:
        ctx.error(f"Recycle Bin unavailable: {e}")


def linux_trash(ctx: ScanContext) -> None:
    info = HOME / ".local/share/Trash/info"
    try:
        for f in info.glob("*.trashinfo"):
            path, dt = "", ""
            for line in f.read_text(errors="replace").splitlines():
                if line.startswith("Path="):
                    from urllib.parse import unquote
                    path = unquote(line[5:])
                elif line.startswith("DeletionDate="):
                    dt = line[13:]
            ts = 0.0
            try:
                ts = time.mktime(time.strptime(dt, "%Y-%m-%dT%H:%M:%S"))
            except ValueError:
                ts = f.stat().st_mtime
            if path:
                ctx.add_event("deleted", path, ts, source="Trash")
                _event_to_findings(ctx, "deleted", path, "Trash")
    except OSError:
        pass


def usb_devices(ctx: ScanContext) -> None:
    if IS_WIN:
        try:
            import winreg  # type: ignore
            base = r"SYSTEM\CurrentControlSet\Enum\USBSTOR"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base) as root:
                i = 0
                while True:
                    try:
                        dev = winreg.EnumKey(root, i)
                    except OSError:
                        break
                    i += 1
                    with winreg.OpenKey(root, dev) as dk:
                        j = 0
                        while True:
                            try:
                                inst = winreg.EnumKey(dk, j)
                            except OSError:
                                break
                            j += 1
                            with winreg.OpenKey(dk, inst) as ik:
                                last = winreg.QueryInfoKey(ik)[2]
                                try:
                                    friendly = winreg.QueryValueEx(ik, "FriendlyName")[0]
                                except OSError:
                                    friendly = dev
                                ctx.add_event("plugged", friendly, filetime_to_ts(last), source="USBSTOR",
                                              note=inst)
        except ImportError:
            pass
        except OSError as e:
            ctx.error(f"USB history unavailable: {e}")
    else:
        base = Path("/sys/bus/usb/devices")
        try:
            for d in base.iterdir():
                prod = d / "product"
                if prod.is_file():
                    manu = (d / "manufacturer").read_text(errors="replace").strip() if (d / "manufacturer").is_file() else ""
                    name = f"{manu} {prod.read_text(errors='replace').strip()}".strip()
                    ctx.add_event("plugged", name, d.stat().st_mtime, source="sysfs", note=d.name)
        except OSError:
            ctx.error("USB devices unavailable")


def run(ctx: ScanContext) -> None:
    ctx.progress("Events: files")
    created_files(ctx)
    ctx.progress("Events: execution / deleted")
    if IS_WIN:
        windows_prefetch_recent(ctx)
        windows_recycle_bin(ctx)
    else:
        linux_trash(ctx)
    ctx.progress("Events: devices")
    usb_devices(ctx)
    ctx.result.events.sort(key=lambda e: e.ts, reverse=True)
