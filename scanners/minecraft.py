"""Minecraft folders: mods / versions / config / saves / root names + jar inspection."""
from __future__ import annotations

import os
import zipfile
from pathlib import Path

<<<<<<< HEAD
from core import jar_analyzer
from core.models import Finding
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
from core.utils import sha256_file
from .base import ScanContext
from .paths import minecraft_roots

META_FILES = ("fabric.mod.json", "quilt.mod.json", "mcmod.info", "META-INF/mods.toml",
              "META-INF/neoforge.mods.toml", "pack.mcmeta", "plugin.yml")
MAX_META = 256 * 1024
MAX_ENTRIES = 20000


<<<<<<< HEAD
def emit_module_report(ctx: ScanContext, rep: jar_analyzer.JarReport, path: Path, label: str, sha: str) -> None:
    risk, reason = jar_analyzer.decide_risk(rep)
    if not risk:
        return
    hits = {**rep.strong, **rep.weak}
    matched = ", ".join(sorted(hits)[:8]) or ", ".join(rep.signatures[:4])
    samples = list(hits.values())[:6] or rep.signatures[:6]
    name = {"signature": "Known cheat client packages", "signature_server": "Cheat client packages in a server plugin",
            "server_plugin": "Cheat-like classes in a server plugin", "modules": "Cheat modules in archive"}[reason]
    ctx.emit(Finding(
        risk=risk, kind="jar", value=path.name, path=str(path), rule_id=f"jar-{reason.replace('_', '-')}",
        rule_name=name, matched=matched, target="entry", desc=jar_analyzer.reason_text(rep, reason),
        sha256=sha, source=label, count=max(len(hits), len(rep.signatures), 1), samples=samples,
        context=rep.kind), (path.name,))


def inspect_jar(ctx: ScanContext, path: Path, label: str, sha: str = "") -> None:
    """Context-aware inspection of a JAR/ZIP: ONE aggregated finding per rule per archive, never per class."""
    try:
        with zipfile.ZipFile(path) as z:
            names = [i.filename for i in z.infolist()[:MAX_ENTRIES]]
            ctx.result.scanned_archives += 1
            rep = jar_analyzer.analyse_names(names, z, str(path))
            wl = (path.name,)
            emit_module_report(ctx, rep, path, label, sha)
            # rule engine (cheat-client packages, custom/user rules) - aggregated per archive
            pkgs = [] if rep.signatures else sorted(rep.packages)   # signature finding already covers packages
            ctx.check_aggregated({"package": pkgs, "entry": sorted(rep.classes | rep.resources)},
                                 kind="jar", value=path.name, path=str(path), sha256=sha, source=label,
                                 whitelist_texts=wl, context=rep.kind)
            nested = sorted({Path(n).name for n in names if n.lower().endswith(".jar")})
            if nested:
                ctx.check_aggregated({"filename": nested}, kind="jar", value=path.name, path=str(path),
                                     sha256=sha, source=label, whitelist_texts=wl, context=rep.kind)
=======
def inspect_jar(ctx: ScanContext, path: Path, label: str, sha: str = "") -> None:
    """Match rules against entry names and mod-metadata text of a jar/zip. Never extracts to disk."""
    try:
        with zipfile.ZipFile(path) as z:
            infos = z.infolist()[:MAX_ENTRIES]
            names = [i.filename for i in infos]
            for n in names:
                if n.endswith("/"):
                    continue
                # only class / resource *names* - cheap and quite telling
                ctx.check("entry", n, kind="jar", value=Path(n).name, path=str(path), sha256=sha,
                          source=label, whitelist_texts=(path.name,))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
            for meta in META_FILES:
                if meta in names:
                    try:
                        raw = z.read(meta)[:MAX_META].decode("utf-8", "replace")
                    except (KeyError, RuntimeError, OSError, zipfile.BadZipFile):
                        continue
<<<<<<< HEAD
                    ctx.check("text", raw, kind="jar", value=path.name, path=str(path), sha256=sha,
                              source=label, whitelist_texts=wl)
                    for line in raw.splitlines()[:80]:
                        low = line.lower()
                        if '"name"' in low or '"id"' in low or "displayname" in low or "modid" in low:
                            ctx.check("name", line.strip(), kind="jar", value=path.name, path=str(path),
                                      sha256=sha, source=label, whitelist_texts=wl)
=======
                    ctx.check("text", raw, kind="jar", value=meta, path=str(path), sha256=sha,
                              source=label, whitelist_texts=(path.name,))
                    # mod name/id from metadata -> "name" target
                    for line in raw.splitlines()[:80]:
                        low = line.lower()
                        if '"name"' in low or '"id"' in low or "displayname" in low or "modid" in low:
                            ctx.check("name", line.strip(), kind="jar", value=meta, path=str(path),
                                      sha256=sha, source=label, whitelist_texts=(path.name,))
            # nested jars (jar-in-jar) are only listed by name
            for n in names:
                if n.lower().endswith(".jar"):
                    ctx.check("filename", Path(n).name, kind="jar", value=Path(n).name, path=f"{path}!{n}",
                              sha256=sha, source=label)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    except zipfile.BadZipFile:
        ctx.error(f"Broken archive: {path}")
    except PermissionError:
        ctx.error(f"Permission denied: {path}")
    except (OSError, RuntimeError, NotImplementedError) as e:
        ctx.error(f"{path}: {e}")


def check_file(ctx: ScanContext, path: Path, label: str, *, deep: bool, hash_it: bool = True) -> None:
    ctx.result.scanned_files += 1
    name = path.name
    sha = sha256_file(path) if hash_it else ""
    ctx.check("filename", name, kind="file", value=name, path=str(path), sha256=sha, source=label)
    ctx.check("path", str(path), kind="file", value=name, path=str(path), sha256=sha, source=label,
              whitelist_texts=(name,))
    if sha:
        ctx.check("sha256", sha, kind="file", value=sha, path=str(path), sha256=sha, source=label,
                  whitelist_texts=(sha,))
    if ctx.rules.yara_rules and path.suffix.lower() in (".jar", ".exe", ".dll", ".zip", ".class"):
        yara_scan(ctx, path, label, sha)
    if deep and path.suffix.lower() in (".jar", ".zip", ".mrpack"):
        inspect_jar(ctx, path, label, sha)


def yara_scan(ctx: ScanContext, path: Path, label: str, sha: str) -> None:
<<<<<<< HEAD
=======
    from core.models import Finding
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    try:
        if path.stat().st_size > 150 * 1024 * 1024:
            return
    except OSError:
        return
    for rule_name, meta in ctx.rules.yara_match_file(str(path)):
        risk = str(meta.get("risk", "HIGH")).upper()
        if risk not in ("INFO", "LOW", "MEDIUM", "HIGH"):
            risk = "HIGH"
        if ctx.rules.is_whitelisted(path.name):
            ctx.result.whitelisted += 1
            continue
        ctx.add_finding(Finding(
            risk=risk, kind="yara", value=rule_name, path=str(path), rule_id=f"yara:{rule_name}",
            rule_name=rule_name, matched=rule_name, target="yara",
            desc={"ru": meta.get("description_ru", ""), "en": meta.get("description_en", "")},
            sha256=sha, source=label))


def _walk_limited(root: Path, max_depth: int):
    """os.walk with depth limit; errors are swallowed (reported by caller)."""
    root_depth = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root, onerror=lambda e: None):
        depth = len(Path(dirpath).parts) - root_depth
        if depth >= max_depth:
            dirnames[:] = []
        yield Path(dirpath), dirnames, filenames


def scan_game_dir(ctx: ScanContext, label: str, root: Path, full: bool) -> None:
    ctx.progress(f"{label}: {root}")
    # 1) root-level names (client folders like "meteor-client", "wurst", "liquidbounce")
    try:
        for p, dirs, files in _walk_limited(root, 3 if full else 2):
            ctx.check_cancel()
            if p.name.lower() in ("assets", "libraries", "logs", "crash-reports", "runtime"):
                dirs[:] = []
                continue
            for d in list(dirs):
                ctx.check("filename", d, kind="file", value=d, path=str(p / d), source=label)
            if p == root:
                continue
            for f in files:
                if f.lower().endswith((".json", ".toml", ".cfg", ".txt", ".yml")) and p.parent == root:
                    ctx.check("filename", f, kind="file", value=f, path=str(p / f), source=label)
    except PermissionError:
        ctx.error(f"Permission denied: {root}")
    except OSError as e:
        ctx.error(f"{root}: {e}")

    # 2) mods (always deep), versions (full only), resourcepacks/shaderpacks names
    for sub, deep, depth in (("mods", True, 3), ("versions", full, 3), ("resourcepacks", full, 1),
                             ("shaderpacks", False, 1), ("config", False, 2), ("saves", False, 1)):
        d = root / sub
        if not d.is_dir():
            continue
        ctx.progress(f"{label}: {sub}")
        try:
            for p, dirs, files in _walk_limited(d, depth):
                ctx.check_cancel()
                if sub == "saves":
                    for dn in dirs:  # world names only; never read world contents
                        ctx.check("name", dn, kind="file", value=dn, path=str(p / dn), source=label)
                    dirs[:] = []
                    continue
                for fn in files:
                    low = fn.lower()
                    fp = p / fn
                    if sub in ("config", "shaderpacks"):
                        ctx.check("filename", fn, kind="file", value=fn, path=str(fp), source=label)
                        continue
                    if low.endswith((".jar", ".zip", ".mrpack", ".disabled", ".exe", ".dll")):
                        check_file(ctx, fp, f"{label}/{sub}", deep=deep or low.endswith(".jar") and sub == "mods")
                for dn in dirs:
                    ctx.check("filename", dn, kind="file", value=dn, path=str(p / dn), source=label)
        except PermissionError:
            ctx.error(f"Permission denied: {d}")
        except OSError as e:
            ctx.error(f"{d}: {e}")


def run(ctx: ScanContext) -> None:
    full = ctx.profile in ("full", "custom")
    roots = minecraft_roots()
    if not roots:
        ctx.error("No Minecraft folders found")
    for label, root in roots:
        ctx.check_cancel()
        scan_game_dir(ctx, label, root, full)
