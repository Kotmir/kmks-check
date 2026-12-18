"""Application constants and persistent settings."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

APP_NAME = "KotMir Checker"
VERSION = "1.0.0"
AUTHOR = "kotmir"
AUTHOR_URL = "https://kotmir.tech/"

ROOT = Path(__file__).resolve().parent.parent
LOCALES_DIR = ROOT / "locales"
BUILTIN_RULES_DIR = ROOT / "rules"


def config_dir() -> Path:
    override = os.environ.get("KOTMIR_CONFIG_DIR")
    if override:
        base = Path(override)
    elif os.name == "nt":
        base = Path(os.environ.get("APPDATA", str(Path.home()))) / "KotMirChecker"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "KotMirChecker"
    base.mkdir(parents=True, exist_ok=True)
    return base


def user_rules_dir() -> Path:
    d = config_dir() / "rules"
    d.mkdir(parents=True, exist_ok=True)
    return d


DEFAULT_WHITELIST = [
    "sodium", "lithium", "iris", "indium", "phosphor", "starlight", "ferritecore",
    "modmenu", "fabric-api", "fabricapi", "quilted-fabric-api", "forge", "neoforge",
    "optifine", "optifabric", "entityculling", "immediatelyfast", "krypton",
    "lazydfu", "smoothboot", "memoryleakfix", "moreculling", "dynamic-fps",
    "journeymap", "xaeros", "xaero", "jei", "rei", "emi", "roughlyenoughitems",
    "mixintrace", "cloth-config", "architectury", "yet_another_config_lib", "yacl",
    "replaymod", "worldedit", "litematica", "tweakeroo", "malilib", "minihud",
    "voicechat", "appleskin", "continuity", "lambdynamiclights", "sodium-extra",
    "reeses-sodium-options", "betterf3", "capes", "essential", "badlion", "lunar",
    "prismlauncher", "modrinth", "curseforge", "atlauncher", "tlauncher",
]

DEFAULT_SETTINGS: dict[str, Any] = {
    "language": "ru",
    "profile": "quick",
    "custom_dir": "",
    "recent_days": 14,
    "custom_detections": [],
    "whitelist": DEFAULT_WHITELIST,
    "disabled_rules": [],
<<<<<<< HEAD
    "webhook_enabled": True,
    "webhook_url": "",          # optional override; default comes from env / config / webhook.local.json
    "webhook_lang": "ru",
    "webhook_notice_ack": False,
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
}


class Settings:
    def __init__(self) -> None:
        self.path = config_dir() / "settings.json"
        self.data: dict[str, Any] = json.loads(json.dumps(DEFAULT_SETTINGS))
        self.load()

    def load(self) -> None:
        try:
            if self.path.exists():
                stored = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(stored, dict):
                    self.data.update(stored)
        except (OSError, ValueError):
            pass  # corrupted settings -> defaults
<<<<<<< HEAD
        from . import custom_detects          # migrate older configs (ids / enabled flags / duplicates)
        self.data["custom_detections"] = custom_detects.normalize_all(self.data.get("custom_detections", []))
        self.data["whitelist"] = custom_detects.normalize_whitelist(self.data.get("whitelist", []))
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def save(self) -> None:
        try:
            self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass

    def __getitem__(self, key: str) -> Any:
        return self.data[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.data[key] = value
        self.save()

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)
