"""Context-aware analysis of the *contents* of a JAR / ZIP (names only, nothing is extracted).

Why this exists: matching words like "scaffold" / "killaura" / "nofall" as plain substrings of every class
name flags legitimate server plugins and libraries (ProtocolLib, SCore, anti-cheats ...) hundreds of times.
Instead we
  1. classify the archive (client mod / server plugin / unknown) from its manifests,
  2. compare the *simple class name* to a list of module names with exact token equality,
  3. weigh ambiguous names by package context, and
  4. aggregate everything into ONE result per archive.
"""
from __future__ import annotations

import json
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import PurePosixPath

SERVER_MANIFESTS = ("plugin.yml", "paper-plugin.yml", "bungee.yml", "velocity-plugin.json", "waterfall.yml")
MOD_MANIFESTS = ("fabric.mod.json", "quilt.mod.json", "META-INF/mods.toml", "META-INF/neoforge.mods.toml", "mcmod.info")

# unambiguous cheat-module names (class simple name must EQUAL one of these after stripping Module/Hack/...)
STRONG = {
    "killaura", "triggerbot", "aimassist", "aimbot", "autoclicker", "crystalaura", "autocrystal", "scaffold",
    "antiknockback", "hitboxes", "hitbox", "nofall", "bhop", "bunnyhop", "autototem", "autoarmor", "autopot",
    "fastplace", "freecam", "fullbright", "wallhack", "autoanchor", "anchoraura", "bedaura", "elytrafly",
    "clickaura", "multiaura", "forcefield", "autoweb", "reachhack",
}
# ambiguous names: only count inside a package that looks like a module tree
WEAK = {"fly", "flight", "speed", "velocity", "reach", "esp", "xray", "step", "timer", "phase", "jesus", "spider",
        "tracers", "nuker", "criticals", "noslow", "safewalk", "sprint", "blink", "longjump", "highjump"}
PACKAGE_HINTS = {"module", "modules", "hack", "hacks", "cheat", "cheats", "feature", "features", "combat",
                 "movement", "render", "exploit", "exploits", "mods", "functions", "clickgui"}
STRIP_SUFFIXES = ("module", "hack", "mod", "feature", "cheat")

# package prefixes of well-known cheat clients (matched against directory paths, lowercase)
CLIENT_SIGNATURES = (
    "meteordevelopment/meteorclient", "net/wurstclient", "net/ccbluex/liquidbounce", "org/bleachhack",
    "bleachhack", "com/salhack", "me/rusherhack", "org/rusherhack", "com/rusherhack", "thunderhack",
    "me/zeroeightsix/kami", "net/futureclient", "club/novoline", "dev/tenacity", "baritone/gui/cheats",
)
CLIENT_RUNTIME_HINTS = ("net/minecraft/client/", "com/mojang/blaze3d/", "net/fabricmc/loader/api/")

_camel = re.compile(r"[^A-Za-z0-9]+")


@dataclass
class JarReport:
    kind: str = "unknown"                 # client_mod | server_plugin | unknown
    manifests: list[str] = field(default_factory=list)
    strong: dict[str, str] = field(default_factory=dict)    # module -> example class path
    weak: dict[str, str] = field(default_factory=dict)
    signatures: list[str] = field(default_factory=list)     # known client package prefixes found
    total_entries: int = 0
    packages: set[str] = field(default_factory=set)         # unique package dirs (depth <= 4)
    classes: set[str] = field(default_factory=set)          # unique simple class names
    resources: set[str] = field(default_factory=set)        # unique non-class file basenames
    client_hints: bool = False
    env: str = ""                         # fabric "environment" value
    server_manifest: bool = False         # a real server manifest exists (not just a /plugins/ folder)

    @property
    def score(self) -> int:
        return 3 * len(self.strong) + len(self.weak)


def simple_class_name(entry: str) -> str:
    base = PurePosixPath(entry).name
    if base.endswith(".class"):
        base = base[:-6]
    return base.split("$")[0]


def normalise_module_name(name: str) -> str:
    low = _camel.sub("", name).lower()
    for suf in STRIP_SUFFIXES:
        if low.endswith(suf) and len(low) > len(suf) + 2:
            low = low[: -len(suf)]
            break
    return low


def classify(names: set[str], zf: zipfile.ZipFile | None = None) -> tuple[str, list[str], str]:
    manifests = [m for m in SERVER_MANIFESTS + MOD_MANIFESTS if m in names]
    env = ""
    if "fabric.mod.json" in names and zf is not None:
        try:
            env = str(json.loads(zf.read("fabric.mod.json")[:262144].decode("utf-8", "replace")).get("environment", ""))
        except (KeyError, ValueError, OSError, RuntimeError, zipfile.BadZipFile):
            env = ""
    has_server = any(m in names for m in SERVER_MANIFESTS)
    has_mod = any(m in names for m in MOD_MANIFESTS)
    if has_server and not has_mod:
        return "server_plugin", manifests, env
    if has_mod and env == "server":
        return "server_plugin", manifests, env
    if has_mod:
        return "client_mod", manifests, env
    return "unknown", manifests, env


def analyse_names(names: list[str], zf: zipfile.ZipFile | None = None, path_hint: str = "") -> JarReport:
    rep = JarReport(total_entries=len(names))
    nameset = set(names)
    rep.kind, rep.manifests, rep.env = classify(nameset, zf)
    rep.server_manifest = rep.kind == "server_plugin"
    low_path = path_hint.replace("\\", "/").lower()
    if rep.kind == "unknown" and "/plugins/" in low_path:
        rep.kind = "server_plugin"
    for n in names:
        if n.endswith("/"):
            continue
        parts = n.split("/")
        low_dir = "/".join(parts[:-1]).lower()
        for k in range(1, min(len(parts), 5)):
            rep.packages.add("/".join(parts[:k]))
        if not rep.client_hints and any(low_dir.startswith(h.rstrip("/")) for h in CLIENT_RUNTIME_HINTS):
            rep.client_hints = True
        for sig in CLIENT_SIGNATURES:
            if low_dir.startswith(sig) and sig not in rep.signatures:
                rep.signatures.append(sig)
        if n.endswith(".class"):
            simple = simple_class_name(n)
            rep.classes.add(simple)
            key = normalise_module_name(simple)
            pkg_tokens = {t for t in re.split(r"[/_\-.]", low_dir) if t}
            if key in STRONG:
                rep.strong.setdefault(key, n)
            elif key in WEAK and pkg_tokens & PACKAGE_HINTS:
                rep.weak.setdefault(key, n)
        else:
            rep.resources.add(parts[-1])
    return rep


def decide_risk(rep: JarReport) -> tuple[str, str]:
    """Return (risk, reason_key). risk '' = nothing worth reporting."""
    client_like = rep.kind != "server_plugin" or rep.client_hints or bool(rep.signatures)
    if rep.signatures and not rep.server_manifest:
        return "HIGH", "signature"
    if rep.signatures:
        return "MEDIUM", "signature_server"
    if not (rep.strong or len(rep.weak) >= 2):
        return "", ""
    if not client_like:
        return "INFO", "server_plugin"
    strong, score = len(rep.strong), rep.score
    if strong >= 2 or score >= 6:
        return "HIGH", "modules"
    if strong == 1 or score >= 3:
        return "MEDIUM", "modules"
    return "LOW", "modules"


def reason_text(rep: JarReport, reason: str) -> dict:
    mods = sorted(set(rep.strong) | set(rep.weak))
    sigs = ", ".join(rep.signatures[:3])
    if reason == "signature":
        return {"ru": f"В пакетах найдены следы известного чит-клиента ({sigs}).",
                "en": f"Packages of a known cheat client found ({sigs})."}
    if reason == "signature_server":
        return {"ru": f"Серверный плагин содержит пакеты чит-клиента ({sigs}) — нужна ручная проверка.",
                "en": f"A server plugin contains cheat-client packages ({sigs}) — check manually."}
    if reason == "server_plugin":
        return {"ru": "Серверный плагин/библиотека: имена классов похожи на читы, но признаков клиентского чита нет "
                      "(вероятно, античит). Информационно.",
                "en": "Server plugin/library: class names resemble cheat modules but there are no client-cheat markers "
                      "(probably an anti-cheat). Informational."}
    kind_ru = {"client_mod": "клиентский мод", "unknown": "архив без манифеста"}.get(rep.kind, rep.kind)
    kind_en = {"client_mod": "client mod", "unknown": "archive without manifest"}.get(rep.kind, rep.kind)
    return {"ru": f"{kind_ru.capitalize()}: классы модулей чита ({', '.join(mods[:8])}); очков риска: {rep.score}.",
            "en": f"{kind_en.capitalize()}: cheat module classes ({', '.join(mods[:8])}); risk score: {rep.score}."}
