"""Browser extensions + download history (databases are copied to temp - browsers may stay open)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from urllib.parse import unquote, urlparse

<<<<<<< HEAD
from core.models import DownloadInfo, ExtInfo, max_risk
=======
from core.models import DownloadInfo, ExtInfo
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
from core.utils import chrome_time_to_ts, cleanup_temp, copy_to_temp
from .base import ScanContext
from .paths import chromium_roots, firefox_profiles_dir


def _resolve_msg(ext_dir: Path, raw_name: str, default_locale: str) -> str:
    if not raw_name.startswith("__MSG_"):
        return raw_name
    key = raw_name[6:-2].lower()
    for loc in dict.fromkeys([default_locale, "en", "en_US", "ru"]):
        if not loc:
            continue
        f = ext_dir / "_locales" / loc / "messages.json"
        try:
            msgs = json.loads(f.read_text(encoding="utf-8-sig"))
            for k, v in msgs.items():
                if k.lower() == key:
                    return str(v.get("message", raw_name))
        except (OSError, ValueError, AttributeError):
            continue
    return raw_name


def _query(ctx: ScanContext, db: Path, sql: str, label: str) -> list[tuple]:
    tmp = copy_to_temp(db)
    if tmp is None:
        ctx.error(f"Unavailable (locked or no access): {db}")
        return []
    try:
        con = sqlite3.connect(f"file:{tmp}?mode=ro", uri=True)
        try:
            return con.execute(sql).fetchall()
        finally:
            con.close()
    except sqlite3.Error as e:
        ctx.error(f"{label}: database error {e}")
        return []
    finally:
        cleanup_temp(tmp)


<<<<<<< HEAD
SUSPICIOUS_EXT = {".jar", ".exe", ".bat", ".cmd", ".ps1", ".vbs", ".dll", ".msi", ".scr", ".com", ".lnk", ".jse", ".wsf"}
ARCHIVE_EXT = {".zip", ".rar", ".7z", ".mrpack"}


def _handle_download(ctx: ScanContext, browser: str, path: str, url: str, ts: float) -> None:
    name = Path(path.replace("\\", "/")).name
    ext = Path(name).suffix.lower()
    before = len(ctx.result.findings)
=======
def _handle_download(ctx: ScanContext, browser: str, path: str, url: str, ts: float) -> None:
    ctx.add_download(DownloadInfo(browser, path, url, ts))
    name = Path(path.replace("\\", "/")).name
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    if path:
        ctx.add_event("created", path, ts, source=f"{browser} download")
    ctx.check("filename", name, kind="download", value=name, path=path, source=browser)
    ctx.check("url", url, kind="download", value=urlparse(url).netloc or url[:60], path=path, source=browser,
              whitelist_texts=(name,))
<<<<<<< HEAD
    risk = ""
    for f in ctx.result.findings[before:]:
        if f.risk != "INFO":
            risk = max_risk(risk, f.risk)
    # executable-like extensions are always interesting; archives only when a signature/rule matched
    suspicious = bool(risk) or ext in SUSPICIOUS_EXT
    ctx.add_download(DownloadInfo(browser, path, url, ts, risk, suspicious))
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def scan_chromium(ctx: ScanContext) -> None:
    for browser, root, root_is_profile in chromium_roots():
        ctx.check_cancel()
        ctx.progress(f"Browser: {browser}")
        try:
            if root_is_profile:
                profiles = [root]
            else:
                profiles = [p for p in root.iterdir()
                            if p.is_dir() and (p.name == "Default" or p.name.startswith("Profile "))]
        except OSError as e:
            ctx.error(f"{browser}: {e}")
            continue
        for prof in profiles:
            # extensions
            ext_root = prof / "Extensions"
            try:
                if ext_root.is_dir():
                    for ext in ext_root.iterdir():
                        if not ext.is_dir():
                            continue
                        versions = sorted([v for v in ext.iterdir() if v.is_dir()])
                        if not versions:
                            continue
                        vdir = versions[-1]
                        try:
                            m = json.loads((vdir / "manifest.json").read_text(encoding="utf-8-sig"))
                        except (OSError, ValueError):
                            continue
                        name = _resolve_msg(vdir, str(m.get("name", ext.name)), str(m.get("default_locale", "")))
                        info = ExtInfo(browser, prof.name, ext.name, name, str(m.get("version", "")))
                        ctx.add_extension(info)
                        ctx.check("name", name, kind="extension", value=name, path=str(vdir),
                                  source=browser)
            except PermissionError:
                ctx.error(f"Permission denied: {ext_root}")
            except OSError as e:
                ctx.error(f"{ext_root}: {e}")
            # downloads
            hist = prof / "History"
            if hist.is_file():
                rows = _query(ctx, hist,
                              "SELECT target_path, COALESCE(tab_url,''), start_time FROM downloads "
                              "ORDER BY start_time DESC LIMIT 500", f"{browser} History")
                for tp, url, st in rows:
                    _handle_download(ctx, browser, tp or "", url or "", chrome_time_to_ts(st or 0))


def scan_firefox(ctx: ScanContext) -> None:
    root = firefox_profiles_dir()
    if not root:
        return
    ctx.progress("Browser: Firefox")
    try:
        profiles = [p for p in root.iterdir() if p.is_dir()]
    except OSError as e:
        ctx.error(f"Firefox: {e}")
        return
    for prof in profiles:
        ctx.check_cancel()
        ej = prof / "extensions.json"
        if ej.is_file():
            try:
                data = json.loads(ej.read_text(encoding="utf-8"))
                for a in data.get("addons", []):
                    if a.get("type") != "extension" or str(a.get("location", "")).startswith("app-"):
                        continue
                    name = (a.get("defaultLocale") or {}).get("name") or a.get("id", "?")
                    ctx.add_extension(ExtInfo("Firefox", prof.name, a.get("id", ""), name, str(a.get("version", ""))))
                    ctx.check("name", name, kind="extension", value=name, path=str(prof), source="Firefox")
            except (OSError, ValueError) as e:
                ctx.error(f"Firefox extensions: {e}")
        pl = prof / "places.sqlite"
        if pl.is_file():
            rows = _query(ctx, pl,
                          "SELECT p.url, a.content, a.dateAdded FROM moz_annos a "
                          "JOIN moz_places p ON p.id=a.place_id "
                          "JOIN moz_anno_attributes n ON n.id=a.anno_attribute_id "
                          "WHERE n.name='downloads/destinationFileURI' ORDER BY a.dateAdded DESC LIMIT 500",
                          "Firefox places")
            for url, dest, added in rows:
                path = unquote(urlparse(dest or "").path)
                if len(path) > 2 and path[0] == "/" and path[2] == ":":   # /C:/Users/...
                    path = path[1:]
                _handle_download(ctx, "Firefox", path, url or "", (added or 0) / 1_000_000)


def run(ctx: ScanContext) -> None:
    scan_chromium(ctx)
    scan_firefox(ctx)
    if not ctx.result.extensions and not ctx.result.downloads:
        ctx.error("No browser data found")
