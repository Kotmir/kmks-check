"""Where Minecraft launchers, browsers and user folders usually live."""
from __future__ import annotations

import os
import sys
from pathlib import Path

IS_WIN = os.name == "nt"
IS_MAC = sys.platform == "darwin"
HOME = Path.home()


def _env(name: str, fallback: Path) -> Path:
    v = os.environ.get(name)
    return Path(v) if v else fallback


APPDATA = _env("APPDATA", HOME / ".config") if IS_WIN else (HOME / "Library/Application Support" if IS_MAC else HOME / ".config")
LOCALAPPDATA = _env("LOCALAPPDATA", HOME / ".local/share") if IS_WIN else (HOME / "Library/Application Support" if IS_MAC else HOME / ".local/share")


def minecraft_roots() -> list[tuple[str, Path]]:
    """(launcher label, game directory) pairs that exist on this machine."""
    cands: list[tuple[str, Path]] = []
    if IS_WIN:
        cands += [("Minecraft", APPDATA / ".minecraft"), ("TLauncher", APPDATA / ".tlauncher"),
                  ("ATLauncher", APPDATA / "ATLauncher"), ("ATLauncher", HOME / "ATLauncher")]
    elif IS_MAC:
        cands += [("Minecraft", APPDATA / "minecraft")]
    else:
        cands += [("Minecraft", HOME / ".minecraft")]
    cands += [("Minecraft", HOME / ".minecraft"), ("TLauncher", HOME / ".tlauncher")]
    out = [(n, p) for n, p in cands if p.exists()]

    # instance-based launchers: every instance has its own game dir
    inst_roots = [
        ("Prism Launcher", APPDATA / "PrismLauncher" / "instances"),
        ("Prism Launcher", HOME / ".local/share/PrismLauncher/instances"),
        ("MultiMC", APPDATA / "MultiMC" / "instances"),
        ("Modrinth App", APPDATA / "ModrinthApp" / "profiles"),
        ("Modrinth App", HOME / ".local/share/ModrinthApp/profiles"),
        ("CurseForge", HOME / "curseforge" / "minecraft" / "Instances"),
        ("ATLauncher", APPDATA / "ATLauncher" / "instances"),
        ("ATLauncher", HOME / "ATLauncher" / "instances"),
    ]
    for label, root in inst_roots:
        try:
            if not root.is_dir():
                continue
            for inst in sorted(root.iterdir()):
                if not inst.is_dir():
                    continue
                game = inst / ".minecraft"
                if not game.is_dir():
                    game = inst / "minecraft"
                out.append((f"{label}: {inst.name}", game if game.is_dir() else inst))
        except OSError:
            continue
    seen, uniq = set(), []
    for n, p in out:
        k = str(p).lower()
        if k not in seen:
            seen.add(k)
            uniq.append((n, p))
    return uniq


def user_folders() -> list[Path]:
    """Folders that typically contain downloads / dropped files."""
    out = []
    for name in ("Downloads", "Desktop", "Documents"):
        p = HOME / name
        if p.is_dir():
            out.append(p)
    return out


def chromium_roots() -> list[tuple[str, Path, bool]]:
    """(browser, user-data root, root_is_profile)."""
    c: list[tuple[str, Path, bool]] = []
    if IS_WIN:
        L, A = LOCALAPPDATA, APPDATA
        c = [("Chrome", L / "Google/Chrome/User Data", False), ("Edge", L / "Microsoft/Edge/User Data", False),
             ("Brave", L / "BraveSoftware/Brave-Browser/User Data", False), ("Vivaldi", L / "Vivaldi/User Data", False),
             ("Opera", A / "Opera Software/Opera Stable", True), ("Opera GX", A / "Opera Software/Opera GX Stable", True)]
    elif IS_MAC:
        S = APPDATA
        c = [("Chrome", S / "Google/Chrome", False), ("Edge", S / "Microsoft Edge", False),
             ("Brave", S / "BraveSoftware/Brave-Browser", False), ("Vivaldi", S / "Vivaldi", False),
             ("Opera", S / "com.operasoftware.Opera", True), ("Opera GX", S / "com.operasoftware.OperaGX", True)]
    else:
        C = HOME / ".config"
        c = [("Chrome", C / "google-chrome", False), ("Chromium", C / "chromium", False),
             ("Edge", C / "microsoft-edge", False), ("Brave", C / "BraveSoftware/Brave-Browser", False),
             ("Vivaldi", C / "vivaldi", False), ("Opera", C / "opera", True)]
    return [x for x in c if x[1].is_dir()]


def firefox_profiles_dir() -> Path | None:
    if IS_WIN:
        p = APPDATA / "Mozilla/Firefox/Profiles"
    elif IS_MAC:
        p = APPDATA / "Firefox/Profiles"
    else:
        p = HOME / ".mozilla/firefox"
    return p if p.is_dir() else None
