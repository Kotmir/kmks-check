"""Scan orchestration - UI independent. Run it from a worker thread."""
from __future__ import annotations

import time
from typing import Callable

from scanners import accounts, archives, browsers, events, minecraft, processes
from scanners.base import ScanCancelled, ScanContext
from .config import Settings
from .history import add_entry
<<<<<<< HEAD
from .models import RISK_ORDER, ScanResult, max_risk
=======
from .models import ScanResult
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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


<<<<<<< HEAD
def _link_downloads(res: ScanResult) -> None:
    """A downloaded archive/jar that produced a finding later in the scan becomes 'suspicious' too."""
    by_path: dict[str, str] = {}
    for f in res.findings:
        if f.risk != "INFO":
            by_path[f.path.split("!")[0].lower()] = max_risk(by_path.get(f.path.split("!")[0].lower(), ""), f.risk)
    for d in res.downloads:
        r = by_path.get(d.path.lower())
        if r:
            d.suspicious = True
            d.risk = max_risk(d.risk, r)


=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
class ScanEngine:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._cancel = False

<<<<<<< HEAD
    def _target(self, profile: str) -> str:
        if profile == "custom":
            return str(self.settings.get("custom_dir", "")) or profile
        return profile

=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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
<<<<<<< HEAD
                          custom_dir=self.settings.get("custom_dir", "") if profile == "custom" else "",
=======
                          custom_dir=self.settings.get("custom_dir", "") if profile in ("custom", "full", "quick") else "",
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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
<<<<<<< HEAD
        ctx.result.cancelled = self._cancel
        ctx.result.target = self._target(profile)
        _link_downloads(ctx.result)
        ctx.result.findings.sort(key=lambda f: (-RISK_ORDER[f.risk], f.kind, f.value.lower()))
=======
        ctx.result.findings.sort(key=lambda f: -["INFO", "LOW", "MEDIUM", "HIGH"].index(f.risk))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        progress(100, "done")
        if save_history and not self._cancel:
            add_entry(ctx.result)
        return ctx.result
