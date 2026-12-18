"""Tiny JSON-based localisation with live language switching (no restart)."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Callable

from .config import LOCALES_DIR

SUPPORTED = ("ru", "en")


class Translator:
    def __init__(self, lang: str = "ru") -> None:
        self._dicts: dict[str, dict[str, str]] = {}
        self._listeners: list[Callable[[str], None]] = []
        self.lang = lang if lang in SUPPORTED else "ru"
        self.reload()

    def reload(self) -> None:
        """(Re)load all dictionaries from locales/*.json - add a new file to add a language."""
        for code in SUPPORTED:
            p = LOCALES_DIR / f"{code}.json"
            try:
                self._dicts[code] = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                self._dicts[code] = {}

    def subscribe(self, fn: Callable[[str], None]) -> None:
        self._listeners.append(fn)

    def set_language(self, lang: str) -> None:
        if lang not in SUPPORTED or lang == self.lang:
            return
        self.lang = lang
        for fn in list(self._listeners):
            try:
                fn(lang)
            except Exception:  # a broken listener must not break the switch
                pass

    def t(self, key: str, **kw) -> str:
        text = self._dicts.get(self.lang, {}).get(key)
        if text is None:
            text = self._dicts.get("en", {}).get(key, key)
        if kw:
            try:
                return text.format(**kw)
            except (KeyError, IndexError, ValueError):
                return text
        return text

    def pick(self, mapping: dict, default: str = "") -> str:
        """Choose the string for the current language from {'ru':..,'en':..}."""
        if not mapping:
            return default
        return mapping.get(self.lang) or mapping.get("en") or next(iter(mapping.values()), default)

    def format_dt(self, ts: float | None, with_seconds: bool = True) -> str:
        if not ts:
            return "—"
        try:
            dt = datetime.fromtimestamp(ts)
        except (OverflowError, OSError, ValueError):
            return "—"
        if self.lang == "ru":
            fmt = "%d.%m.%Y %H:%M:%S" if with_seconds else "%d.%m.%Y %H:%M"
        else:
            fmt = "%b %d, %Y %I:%M:%S %p" if with_seconds else "%b %d, %Y %I:%M %p"
        return dt.strftime(fmt)


i18n = Translator()


def tr(key: str, **kw) -> str:
    return i18n.t(key, **kw)
