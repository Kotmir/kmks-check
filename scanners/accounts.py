"""Local Minecraft profiles (nickname / UUID only).

PRIVACY: access tokens, refresh tokens, passwords, e-mails and cookies are NEVER read or stored.
<<<<<<< HEAD
SQL queries select explicit non-secret columns only; JSON readers pick explicit keys only.
Every probed location is recorded in result.account_sources so the UI can show what was checked.
"""
from __future__ import annotations

import configparser
import gzip
import hashlib
import json
import re
import sqlite3
=======
Only display name + UUID are extracted from the launcher account files.
"""
from __future__ import annotations

import hashlib
import json
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
import uuid as uuidlib
from pathlib import Path

from core.models import Account
<<<<<<< HEAD
from core.utils import cleanup_temp, copy_to_temp
from .base import ScanContext
from .paths import APPDATA, HOME, IS_MAC, IS_WIN, minecraft_roots

NICK_RE = re.compile(r"^[A-Za-z0-9_]{3,16}$")
SETTING_USER = re.compile(r"Setting user:\s*([A-Za-z0-9_]{3,16})")
=======
from .base import ScanContext
from .paths import APPDATA, HOME, IS_WIN, minecraft_roots
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def offline_uuid(name: str) -> str:
    h = bytearray(hashlib.md5(("OfflinePlayer:" + name).encode("utf-8")).digest())
    h[6] = (h[6] & 0x0F) | 0x30
    h[8] = (h[8] & 0x3F) | 0x80
    return str(uuidlib.UUID(bytes=bytes(h)))


def _dash(u: str) -> str:
    u = (u or "").replace("-", "")
<<<<<<< HEAD
    return f"{u[:8]}-{u[8:12]}-{u[12:16]}-{u[16:20]}-{u[20:]}" if len(u) == 32 else (u or "")
=======
    return f"{u[:8]}-{u[8:12]}-{u[12:16]}-{u[16:20]}-{u[20:]}" if len(u) == 32 else u
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def _kind(name: str, uid: str, hint: str = "") -> str:
    if hint:
        return hint
<<<<<<< HEAD
    if not uid:
        return "unknown"
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    try:
        return "offline" if _dash(uid).lower() == offline_uuid(name) else "online"
    except Exception:
        return "unknown"


<<<<<<< HEAD
def _read_json(ctx: ScanContext, launcher: str, p: Path):
    """Read a JSON file; records the probe result. Returns parsed data or None."""
    try:
        if not p.is_file():
            ctx.add_account_source(launcher, p, "missing")
            return None
        data = json.loads(p.read_text(encoding="utf-8-sig", errors="replace"))
        return data
    except PermissionError:
        ctx.add_account_source(launcher, p, "error")
        ctx.error(f"Permission denied: {p}")
    except (OSError, ValueError) as e:
        ctx.add_account_source(launcher, p, "error")
=======
def _load(ctx: ScanContext, p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None
    except PermissionError:
        ctx.error(f"Permission denied: {p}")
    except (OSError, ValueError) as e:
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        ctx.error(f"{p.name}: {e}")
    return None


<<<<<<< HEAD
def _add(ctx: ScanContext, launcher: str, name: str, uid: str, path: Path, source: str, hint: str = "") -> bool:
    name = (name or "").strip()
    if not name or "@" in name or len(name) > 32:      # never store e-mail style logins
        return False
    ctx.add_account(Account(launcher, name, _dash(uid), _kind(name, uid, hint), str(path), source))
    return True


# ---------------------------------------------------------------- per launcher
def official(ctx: ScanContext, label: str, root: Path) -> None:
    n = 0
    p = root / "launcher_accounts.json"
    data = _read_json(ctx, label, p)
    if isinstance(data, dict):
        for acc in (data.get("accounts") or {}).values():
            prof = (acc or {}).get("minecraftProfile") or {}      # only id + name, never tokens
            if _add(ctx, label, prof.get("name", ""), prof.get("id", ""), root, p.name):
                n += 1
        ctx.add_account_source(label, p, "found" if n else "empty", n)

    for fname in ("launcher_profiles.json", "tlauncher_profiles.json"):
        p = root / fname
        if not p.exists():
            continue
        data = _read_json(ctx, label, p)
        c = 0
=======
def official(ctx: ScanContext, label: str, root: Path) -> None:
    # launcher_accounts.json (modern) - read ONLY minecraftProfile.id / name
    data = _load(ctx, root / "launcher_accounts.json")
    if isinstance(data, dict):
        for acc in (data.get("accounts") or {}).values():
            prof = (acc or {}).get("minecraftProfile") or {}
            if prof.get("name"):
                ctx.add_account(Account(label, prof["name"], _dash(prof.get("id", "")),
                                        _kind(prof["name"], prof.get("id", "")), str(root)))
    # legacy / TLauncher authenticationDatabase - only displayName + uuid key (never username/email/tokens)
    for fname in ("launcher_profiles.json", "tlauncher_profiles.json"):
        data = _load(ctx, root / fname)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        if isinstance(data, dict):
            for uid, acc in (data.get("authenticationDatabase") or {}).items():
                if not isinstance(acc, dict):
                    continue
                name = acc.get("displayName") or ""
                for pr in (acc.get("profiles") or {}).values():
<<<<<<< HEAD
                    if isinstance(pr, dict):
                        name = name or pr.get("displayName", "")
                if _add(ctx, label, name, uid, root, fname):
                    c += 1
            ctx.add_account_source(label, p, "found" if c else "empty", c)

    p = root / "usernamecache.json"
    data = _read_json(ctx, label, p) if p.exists() else None
    if isinstance(data, dict):
        c = sum(1 for uid, nm in data.items() if isinstance(nm, str) and _add(ctx, label, nm, uid, root, p.name))
        ctx.add_account_source(label, p, "found" if c else "empty", c)

    tl = root / "tlauncher-2.0.properties"
    if tl.is_file():                                     # best effort: plain key=value file
        c = 0
        try:
            cp = configparser.RawConfigParser()
            cp.read_string("[x]\n" + tl.read_text(encoding="utf-8", errors="replace"))
            for key, val in cp["x"].items():
                if key.endswith(("username", "nickname")) and NICK_RE.match(val.strip()):
                    c += _add(ctx, label, val.strip(), "", root, tl.name, "unknown")
        except (configparser.Error, OSError) as e:
            ctx.error(f"{tl.name}: {e}")
        ctx.add_account_source(label, tl, "found" if c else "empty", c)


def from_logs(ctx: ScanContext, label: str, root: Path) -> None:
    """'Setting user: Nick' is printed by the game at start-up - works for every launcher, incl. offline."""
    logs = root / "logs"
    if not logs.is_dir():
        ctx.add_account_source(label, logs, "missing")
        return
    names: list[str] = []
    try:
        files = [logs / "latest.log"] + sorted(logs.glob("*.log.gz"), reverse=True)[:8]
        for f in files:
            if not f.is_file():
                continue
            try:
                raw = (gzip.open(f, "rb") if f.suffix == ".gz" else open(f, "rb")).read(200_000)
                names += SETTING_USER.findall(raw.decode("utf-8", "replace"))
            except (OSError, EOFError):
                continue
    except OSError as e:
        ctx.add_account_source(label, logs, "error")
        ctx.error(f"{logs}: {e}")
        return
    uniq = list(dict.fromkeys(names))
    for nm in uniq:
        _add(ctx, label, nm, "", root, "logs/latest.log", "unknown")
    ctx.add_account_source(label, logs, "found" if uniq else "empty", len(uniq))
=======
                    name = name or pr.get("displayName", "")
                if name:
                    ctx.add_account(Account(label, name, _dash(uid), _kind(name, uid), str(root)))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def prism(ctx: ScanContext) -> None:
    for label, p in (("Prism Launcher", APPDATA / "PrismLauncher" / "accounts.json"),
                     ("Prism Launcher", HOME / ".local/share/PrismLauncher/accounts.json"),
                     ("MultiMC", APPDATA / "MultiMC" / "accounts.json")):
<<<<<<< HEAD
        if IS_WIN and ".local" in p.parts:        # Linux-only location, don't list it as "missing" on Windows
            continue
        data = _read_json(ctx, label, p)
        if not isinstance(data, dict):
            continue
        n = 0
        for acc in data.get("accounts", []):
            prof = (acc or {}).get("profile") or {}
            hint = "offline" if str((acc or {}).get("type", "")).lower() == "offline" else "online"
            n += _add(ctx, label, prof.get("name", ""), prof.get("id", ""), p.parent, p.name, hint)
        ctx.add_account_source(label, p, "found" if n else "empty", n)


def modrinth(ctx: ScanContext) -> None:
    if IS_WIN:
        db = APPDATA / "ModrinthApp" / "app.db"
    elif IS_MAC:
        db = APPDATA / "ModrinthApp" / "app.db"
    else:
        db = HOME / ".local/share/ModrinthApp/app.db"
    if not db.is_file():
        ctx.add_account_source("Modrinth App", db, "missing")
        return
    tmp = copy_to_temp(db)
    if tmp is None:
        ctx.add_account_source("Modrinth App", db, "error")
        ctx.error(f"Modrinth App database is locked or unreadable: {db}")
        return
    n = 0
    try:
        con = sqlite3.connect(f"file:{tmp}?mode=ro", uri=True)
        try:
            cols = {r[1] for r in con.execute("PRAGMA table_info(minecraft_users)")}
            if not {"uuid", "username"} <= cols:
                ctx.add_account_source("Modrinth App", db, "unsupported")
                return
            for uid, name in con.execute("SELECT uuid, username FROM minecraft_users"):  # no token columns
                n += _add(ctx, "Modrinth App", str(name), str(uid), db.parent, "app.db")
        finally:
            con.close()
        ctx.add_account_source("Modrinth App", db, "found" if n else "empty", n)
    except sqlite3.Error as e:
        ctx.add_account_source("Modrinth App", db, "error")
        ctx.error(f"Modrinth App: {e}")
    finally:
        cleanup_temp(tmp)


def atlauncher(ctx: ScanContext) -> None:
    for p in (APPDATA / "ATLauncher" / "accounts.json", HOME / "ATLauncher" / "accounts.json"):
        if not p.exists():
            continue
        data = _read_json(ctx, "ATLauncher", p)
        items = data if isinstance(data, list) else (data.get("accounts", []) if isinstance(data, dict) else [])
        n = 0
        for acc in items:
            if isinstance(acc, dict):      # 'username' can be an e-mail -> only minecraftUsername is used
                n += _add(ctx, "ATLauncher", acc.get("minecraftUsername", ""), acc.get("uuid", ""), p.parent, p.name)
        ctx.add_account_source("ATLauncher", p, "found" if n else "empty", n)
        return
    ctx.add_account_source("ATLauncher", APPDATA / "ATLauncher" / "accounts.json", "missing")


def curseforge(ctx: ScanContext) -> None:
    root = HOME / "curseforge" / "minecraft"
    if root.is_dir():
        ctx.add_account_source("CurseForge", root, "unsupported")   # the app keeps no local nickname list
    else:
        ctx.add_account_source("CurseForge", root, "missing")
=======
        data = _load(ctx, p)
        if not isinstance(data, dict):
            continue
        for acc in data.get("accounts", []):
            prof = acc.get("profile") or {}
            if prof.get("name"):
                hint = "offline" if str(acc.get("type", "")).lower() == "offline" else "online"
                ctx.add_account(Account(label, prof["name"], _dash(prof.get("id", "")), hint, str(p.parent)))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def run(ctx: ScanContext) -> None:
    ctx.progress("Accounts")
<<<<<<< HEAD
    seen_roots: set[str] = set()
    for label, root in minecraft_roots():
        key = str(root).lower()
        if key in seen_roots:
            continue
        seen_roots.add(key)
        base = label.split(":")[0]
        try:
            if base in ("Minecraft", "TLauncher"):
                official(ctx, base, root)
            from_logs(ctx, base, root)
        except Exception as e:      # one broken launcher must not hide the others
            ctx.error(f"accounts/{label}: {type(e).__name__}: {e}")
    for fn in (prism, modrinth, atlauncher, curseforge):
        try:
            fn(ctx)
        except Exception as e:
            ctx.error(f"accounts/{fn.__name__}: {type(e).__name__}: {e}")

    # de-duplicate; prefer entries that carry a UUID over log-only ones
    best: dict[str, Account] = {}
    for a in ctx.result.accounts:
        k = a.name.lower()
        cur = best.get(k)
        if cur is None or (not cur.uuid and a.uuid) or (cur.kind == "unknown" and a.kind != "unknown"):
            best[k] = a
    ctx.result.accounts[:] = list(best.values())
=======
    seen_roots = set()
    for label, root in minecraft_roots():
        base_label = label.split(":")[0]
        if str(root) in seen_roots:
            continue
        seen_roots.add(str(root))
        if base_label in ("Minecraft", "TLauncher"):
            official(ctx, base_label, root)
    prism(ctx)
    # de-duplicate
    uniq, seen = [], set()
    for a in ctx.result.accounts:
        k = (a.launcher, a.name.lower(), a.uuid)
        if k not in seen:
            seen.add(k)
            uniq.append(a)
    ctx.result.accounts[:] = uniq
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
