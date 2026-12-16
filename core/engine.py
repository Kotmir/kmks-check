"""Scan orchestration - UI independent. Run it from a worker thread."""
from __future__ import annotations

import time
from typing import Callable

from scanners import accounts, archives, browsers, events, minecraft, processes
from scanners.base import ScanCancelled, ScanContext
from .config import Settings
from .history import add_entry
from .models import ScanResult
from .rules_engine import RuleSet

# (key, module, profiles it runs in)
STEPS = [
    ("minecraft", minecraft, ("quick", "full", "custom")),
    ("archives", archives, ("quick", "full", "custom")),
    ("browsers", browsers, ("quick", "full")),
    ("processes", processes, ("quick", "full", "custom")),
    ("events", events, ("quick", "full", "custom")),
    ("accounts", accounts, ("quick", "full", "custom")),
]
PROFILES = ("quick", "full", "custom")


def build_ruleset(settings: Settings) -> RuleSet:
    return RuleSet(disabled=settings.get("disabled_rules", []),
                   custom=settings.get("custom_detections", []),
                   whitelist=settings.get("whitelist", []))


class ScanEngine:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._cancel = False

    def cancel(self) -> None:
        self._cancel = True

    def run(self, profile: str = "quick", progress: Callable[[int, str], None] | None = None,
            only: tuple[str, ...] | None = None, save_history: bool = True) -> ScanResult:
        progress = progress or (lambda pct, text: None)
        self._cancel = False
        ruleset = build_ruleset(self.settings)
        steps = [s for s in STEPS if profile in s[2] and (only is None or s[0] in only)]
        total = max(len(steps), 1)
        state = {"i": 0}

        def _p(text: str) -> None:
            progress(int(state["i"] / total * 100), text)

        ctx = ScanContext(ruleset, profile=profile, recent_days=int(self.settings.get("recent_days", 14)),
                          custom_dir=self.settings.get("custom_dir", "") if profile in ("custom", "full", "quick") else "",
                          progress=_p, is_cancelled=lambda: self._cancel)
        ctx.result.started = time.time()
        for e in ruleset.errors:
            ctx.error(f"rules: {e}")
        if ruleset.yara_error:
            ctx.error(f"YARA: {ruleset.yara_error}")
        try:
            for key, mod, _profiles in steps:
                state["i"] += 0
                _p(key)
                try:
                    mod.run(ctx)
                except ScanCancelled:
                    raise
                except Exception as e:  # a scanner must never crash the whole scan
                    ctx.error(f"{key}: {type(e).__name__}: {e}")
                state["i"] += 1
        except ScanCancelled:
            ctx.error("Scan cancelled by user")
        ctx.result.finished = time.time()
        ctx.result.findings.sort(key=lambda f: -["INFO", "LOW", "MEDIUM", "HIGH"].index(f.risk))
        progress(100, "done")
        if save_history and not self._cancel:
            add_entry(ctx.result)
        return ctx.result
