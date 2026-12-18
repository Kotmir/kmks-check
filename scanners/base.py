"""Scan context shared by all scanners + rule-evaluation helpers."""
from __future__ import annotations

import time
from typing import Callable

<<<<<<< HEAD
from core.models import (Account, AccountSource, DownloadInfo, Event, ExtInfo, Finding, ProcInfo, ScanResult,
                         SysCheck)
=======
from core.models import Account, DownloadInfo, Event, ExtInfo, Finding, ProcInfo, ScanResult, SysCheck
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
from core.rules_engine import RuleSet


class ScanCancelled(Exception):
    pass


class ScanContext:
    def __init__(self, ruleset: RuleSet, profile: str = "quick", recent_days: int = 14,
                 custom_dir: str = "", progress: Callable[[str], None] | None = None,
                 is_cancelled: Callable[[], bool] | None = None) -> None:
        self.rules = ruleset
        self.profile = profile
        self.recent_days = recent_days
        self.custom_dir = custom_dir
        self.result = ScanResult(profile=profile)
        self._progress = progress or (lambda s: None)
        self._is_cancelled = is_cancelled or (lambda: False)
        self._seen: set[tuple] = set()

    # ---- control -------------------------------------------------------
    def check_cancel(self) -> None:
        if self._is_cancelled():
            raise ScanCancelled()

    def progress(self, text: str) -> None:
        self._progress(text)

    def error(self, msg: str) -> None:
        """Record a non-fatal problem (permission denied, locked DB, broken archive...)."""
        if msg not in self.result.errors:
            self.result.errors.append(msg)

    # ---- emitters ------------------------------------------------------
    def add_event(self, action: str, path: str, ts: float, source: str = "", note: str = "") -> Event:
        ev = Event(action=action, path=path, ts=ts, source=source, note=note)
        self.result.events.append(ev)
        return ev

    def add_account(self, a: Account) -> None:
        self.result.accounts.append(a)

<<<<<<< HEAD
    def add_account_source(self, launcher: str, path: str, status: str, count: int = 0) -> None:
        self.result.account_sources.append(AccountSource(launcher, str(path), status, count))

=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    def add_process(self, p: ProcInfo) -> None:
        self.result.processes.append(p)

    def add_extension(self, e: ExtInfo) -> None:
        self.result.extensions.append(e)

    def add_download(self, d: DownloadInfo) -> None:
        self.result.downloads.append(d)

    def add_syscheck(self, key: str, status: str, value: str = "") -> None:
        self.result.syschecks.append(SysCheck(key, status, value))

    def add_finding(self, f: Finding) -> None:
        key = (f.rule_id, f.path, f.value)
        if key in self._seen:
            return
        self._seen.add(key)
        if not f.ts:
            f.ts = time.time()
        self.result.findings.append(f)

    # ---- rule helpers --------------------------------------------------
<<<<<<< HEAD
    def emit(self, f: Finding, whitelist_texts: tuple[str, ...] = ()) -> bool:
        """Add a finding applying the whitelist policy. Returns True if it was added.

        A trusted *name* is easy to fake (cheats get renamed to "sodium.jar"), so HIGH findings are only
        downgraded to MEDIUM; only an exact trusted SHA-256 suppresses them completely.
        """
        level = self.rules.whitelist_level(whitelist_texts or (f.value,), f.sha256)
        if level:
            if level == 2 or f.risk != "HIGH":
                self.result.whitelisted += 1
                return False
            f.risk = "MEDIUM"
            note = {"ru": " (имя в белом списке — понижено с HIGH)", "en": " (name is whitelisted — downgraded from HIGH)"}
            f.desc = {k: v + note.get(k, "") for k, v in (f.desc or {"ru": f.rule_name, "en": f.rule_name}).items()}
        before = len(self.result.findings)
        self.add_finding(f)
        return len(self.result.findings) > before

    def check(self, target: str, text: str, *, kind: str, value: str, path: str,
              sha256: str = "", source: str = "", whitelist_texts: tuple[str, ...] = ()) -> int:
        """Run all rules for (*target*, *text*); emit findings. Returns number emitted."""
        n = 0
        for rule, matched in self.rules.evaluate(target, text):
            f = Finding(risk=rule.risk, kind=kind, value=value, path=path, rule_id=rule.id,
                        rule_name=rule.name, matched=matched, target=target, desc=rule.desc,
                        sha256=sha256, source=source)
            n += self.emit(f, whitelist_texts)
        return n

    def check_aggregated(self, candidates: dict[str, list[str]], *, kind: str, value: str, path: str,
                         sha256: str = "", source: str = "", whitelist_texts: tuple[str, ...] = (),
                         context: str = "") -> int:
        """Evaluate many names (grouped per rule target) and emit ONE finding per rule for the whole archive.

        candidates: {"entry": [...], "package": [...], "filename": [...]}
        """
        hits: dict[str, dict] = {}
        for target, texts in candidates.items():
            for text in texts:
                for rule, matched in self.rules.evaluate(target, text):
                    h = hits.setdefault(rule.id, {"rule": rule, "target": target, "matched": [], "samples": []})
                    if matched.lower() not in [m.lower() for m in h["matched"]]:
                        h["matched"].append(matched)
                    h["samples"].append(text)
        n = 0
        for h in hits.values():
            rule = h["rule"]
            samples = list(dict.fromkeys(h["samples"]))
            f = Finding(risk=rule.risk, kind=kind, value=value, path=path, rule_id=rule.id,
                        rule_name=rule.name, matched=", ".join(h["matched"][:6]), target=h["target"],
                        desc=rule.desc, sha256=sha256, source=source, count=len(samples),
                        samples=samples[:6], context=context)
            n += self.emit(f, whitelist_texts)
=======
    def check(self, target: str, text: str, *, kind: str, value: str, path: str,
              sha256: str = "", source: str = "", whitelist_texts: tuple[str, ...] = (),
              min_risk: str = "") -> int:
        """Run all rules for (*target*, *text*); emit findings. Returns number emitted."""
        n = 0
        for rule, matched in self.rules.evaluate(target, text):
            risk, desc = rule.risk, rule.desc
            level = self.rules.whitelist_level(whitelist_texts or (value,), sha256)
            if level:
                # A trusted *name* is easy to fake (cheats get renamed to "sodium.jar"), so HIGH findings
                # are only downgraded; only an exact trusted SHA-256 fully suppresses them.
                if level == 2 or rule.risk != "HIGH":
                    self.result.whitelisted += 1
                    continue
                risk = "MEDIUM"
                desc = {k: v + (" (имя в белом списке — понижено с HIGH)" if k == "ru"
                                else " (name is whitelisted — downgraded from HIGH)")
                        for k, v in (rule.desc or {"ru": rule.name, "en": rule.name}).items()}
            self.add_finding(Finding(
                risk=risk, kind=kind, value=value, path=path, rule_id=rule.id,
                rule_name=rule.name, matched=matched, target=target, desc=desc,
                sha256=sha256, source=source))
            n += 1
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        return n
