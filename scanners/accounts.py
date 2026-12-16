"""Local Minecraft profiles (nickname / UUID only).

PRIVACY: access tokens, refresh tokens, passwords, e-mails and cookies are NEVER read or stored.
Only display name + UUID are extracted from the launcher account files.
"""
from __future__ import annotations

import hashlib
import json
import uuid as uuidlib
from pathlib import Path

from core.models import Account
from .base import ScanContext
from .paths import APPDATA, HOME, IS_WIN, minecraft_roots


def offline_uuid(name: str) -> str:
    h = bytearray(hashlib.md5(("OfflinePlayer:" + name).encode("utf-8")).digest())
    h[6] = (h[6] & 0x0F) | 0x30
    h[8] = (h[8] & 0x3F) | 0x80
    return str(uuidlib.UUID(bytes=bytes(h)))


def _dash(u: str) -> str:
    u = (u or "").replace("-", "")
    return f"{u[:8]}-{u[8:12]}-{u[12:16]}-{u[16:20]}-{u[20:]}" if len(u) == 32 else u


def _kind(name: str, uid: str, hint: str = "") -> str:
    if hint:
        return hint
    try:
        return "offline" if _dash(uid).lower() == offline_uuid(name) else "online"
    except Exception:
        return "unknown"


def _load(ctx: ScanContext, p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None
    except PermissionError:
        ctx.error(f"Permission denied: {p}")
    except (OSError, ValueError) as e:
        ctx.error(f"{p.name}: {e}")
    return None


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
        if isinstance(data, dict):
            for uid, acc in (data.get("authenticationDatabase") or {}).items():
                if not isinstance(acc, dict):
                    continue
                name = acc.get("displayName") or ""
                for pr in (acc.get("profiles") or {}).values():
                    name = name or pr.get("displayName", "")
                if name:
                    ctx.add_account(Account(label, name, _dash(uid), _kind(name, uid), str(root)))


def prism(ctx: ScanContext) -> None:
    for label, p in (("Prism Launcher", APPDATA / "PrismLauncher" / "accounts.json"),
                     ("Prism Launcher", HOME / ".local/share/PrismLauncher/accounts.json"),
                     ("MultiMC", APPDATA / "MultiMC" / "accounts.json")):
        data = _load(ctx, p)
        if not isinstance(data, dict):
            continue
        for acc in data.get("accounts", []):
            prof = acc.get("profile") or {}
            if prof.get("name"):
                hint = "offline" if str(acc.get("type", "")).lower() == "offline" else "online"
                ctx.add_account(Account(label, prof["name"], _dash(prof.get("id", "")), hint, str(p.parent)))


def run(ctx: ScanContext) -> None:
    ctx.progress("Accounts")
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
