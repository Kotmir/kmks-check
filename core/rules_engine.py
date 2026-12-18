"""Rule engine: JSON rules (always available) + optional YARA (yara-python).

JSON rule format (rules/*.json, a list or {"rules": [...]}):
{
  "id": "my-rule", "name": "Readable name", "risk": "HIGH|MEDIUM|LOW|INFO",
  "targets": ["filename","path","entry","text","cmdline","process","url","name","sha256"],
  "mode": "substr | regex | endswith | sha256",
  "patterns": ["..."],
  "desc": {"ru": "...", "en": "..."},
  "enabled": true
}
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

<<<<<<< HEAD
from . import custom_detects
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
from .config import BUILTIN_RULES_DIR, user_rules_dir

try:  # optional dependency
    import yara  # type: ignore
    HAS_YARA = True
except Exception:  # ImportError or a broken native lib
    yara = None  # type: ignore
    HAS_YARA = False

VALID_RISKS = {"INFO", "LOW", "MEDIUM", "HIGH"}
<<<<<<< HEAD
VALID_TARGETS = {"filename", "path", "entry", "package", "text", "cmdline", "process", "url", "name", "sha256"}
=======
VALID_TARGETS = {"filename", "path", "entry", "text", "cmdline", "process", "url", "name", "sha256"}
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


@dataclass
class Rule:
    id: str
    name: str
    risk: str
    targets: list[str]
    mode: str
    patterns: list[str]
    desc: dict = field(default_factory=dict)
    enabled: bool = True
    source: str = "builtin"       # builtin | user | custom
    file: str = ""
    _compiled: list = field(default_factory=list, repr=False)

    def compile(self) -> None:
        self._compiled = []
        if self.mode == "regex":
            for p in self.patterns:
                try:
                    self._compiled.append(re.compile(p, re.IGNORECASE))
                except re.error:
                    continue

    def match(self, target: str, text: str) -> str | None:
        """Return the matched fragment or None."""
        if not self.enabled or target not in self.targets or not text:
            return None
        if self.mode == "regex":
            for rx in self._compiled:
                m = rx.search(text)
                if m:
                    return m.group(0)
            return None
        low = text.lower()
        if self.mode == "sha256":
            for p in self.patterns:
                if p.lower() == low:
                    return p
            return None
        if self.mode == "endswith":
            for p in self.patterns:
                if low.endswith(p.lower()):
                    return p
            return None
        for p in self.patterns:  # substr
            if p and p.lower() in low:
                return p
        return None


def _rule_from_dict(d: dict, source: str, file: str) -> Rule | None:
    try:
        risk = str(d.get("risk", "LOW")).upper()
        if risk not in VALID_RISKS:
            risk = "LOW"
        targets = [t for t in d.get("targets", ["filename"]) if t in VALID_TARGETS]
        mode = d.get("mode", "substr")
        if mode not in ("substr", "regex", "endswith", "sha256"):
            mode = "substr"
        patterns = [str(p) for p in d.get("patterns", []) if str(p)]
        r = Rule(
            id=str(d["id"]), name=str(d.get("name", d["id"])), risk=risk, targets=targets,
            mode=mode, patterns=patterns, desc=d.get("desc", {}) or {},
            enabled=bool(d.get("enabled", True)), source=source, file=file,
        )
        r.compile()
        return r
    except (KeyError, TypeError):
        return None


def load_json_rules(directory: Path, source: str) -> tuple[list[Rule], list[str]]:
    rules: list[Rule] = []
    errors: list[str] = []
    if not directory.exists():
        return rules, errors
    for p in sorted(directory.glob("*.json")):
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            items = raw.get("rules", []) if isinstance(raw, dict) else raw
            for d in items:
                r = _rule_from_dict(d, source, p.name)
                if r:
                    rules.append(r)
                else:
                    errors.append(f"{p.name}: invalid rule entry")
        except (OSError, ValueError) as e:
            errors.append(f"{p.name}: {e}")
    return rules, errors


class RuleSet:
    def __init__(self, disabled: list[str] | None = None, custom: list[dict] | None = None,
                 whitelist: list[str] | None = None) -> None:
        self.errors: list[str] = []
        self.rules: list[Rule] = []
        self.whitelist = [w.lower().strip() for w in (whitelist or []) if w.strip()]
        self.yara_rules = None
        self.yara_files: list[Path] = []
        self.yara_error = ""
        self._disabled = set(disabled or [])
        self._wl_set = set(self.whitelist)
        # name entries match on token boundaries, so "rei" no longer whitelists "reinjector"
        self._wl_rx = [re.compile(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])")
                       for w in self.whitelist if len(w) != 64]
        self._load(custom or [])

    # ---- loading -------------------------------------------------------
    def _load(self, custom: list[dict]) -> None:
        builtin, e1 = load_json_rules(BUILTIN_RULES_DIR, "builtin")
        user, e2 = load_json_rules(user_rules_dir(), "user")
        self.errors += e1 + e2
        self.rules = builtin + user
<<<<<<< HEAD
        for c in custom_detects.normalize_all(custom):
            d = custom_detects.to_rule_dict(c)
            r = _rule_from_dict(d, "custom", "settings") if d else None
=======
        for i, c in enumerate(custom):
            r = self._custom_to_rule(i, c)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
            if r:
                self.rules.append(r)
        for r in self.rules:
            if r.id in self._disabled:
                r.enabled = False
        self._load_yara()

<<<<<<< HEAD
=======
    @staticmethod
    def _custom_to_rule(i: int, c: dict) -> Rule | None:
        pattern = str(c.get("pattern", "")).strip()
        if not pattern:
            return None
        kind = c.get("kind", "keyword")
        targets_map = {
            "keyword": ["filename", "entry", "cmdline", "process", "name"],
            "path": ["path"],
            "extension": ["filename"],
            "mod": ["filename", "entry", "name"],
            "process": ["process", "cmdline"],
        }
        mode = "endswith" if kind == "extension" else "substr"
        if kind == "extension" and not pattern.startswith("."):
            pattern = "." + pattern
        risk = str(c.get("risk", "MEDIUM")).upper()
        r = Rule(
            id=f"custom-{i}", name=f"Custom: {pattern}", risk=risk if risk in VALID_RISKS else "MEDIUM",
            targets=targets_map.get(kind, ["filename"]), mode=mode, patterns=[pattern],
            desc={"ru": f"Пользовательский детект ({kind}): «{pattern}»",
                  "en": f"Custom detection ({kind}): \"{pattern}\""},
            source="custom",
        )
        r.compile()
        return r

>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    def _load_yara(self) -> None:
        self.yara_files = []
        for d in (BUILTIN_RULES_DIR / "yara", user_rules_dir()):
            if d.exists():
                self.yara_files += sorted(list(d.glob("*.yar")) + list(d.glob("*.yara")))
        if not HAS_YARA or not self.yara_files:
            return
        try:
            self.yara_rules = yara.compile(
                filepaths={f"f{i}": str(p) for i, p in enumerate(self.yara_files)})
        except Exception as e:  # syntax error in a rule file
            self.yara_error = str(e)
            self.yara_rules = None

    # ---- matching ------------------------------------------------------
    def whitelist_level(self, texts: tuple[str, ...], sha256: str = "") -> int:
        """2 = exact SHA-256 is whitelisted, 1 = a whitelisted name token is present, 0 = no."""
        if not self.whitelist:
            return 0
        if sha256 and sha256.lower() in self._wl_set:
            return 2
        for t in texts:
            low = (t or "").lower()
            if not low:
                continue
            if low in self._wl_set:
                return 2 if len(low) == 64 else 1
            for rx in self._wl_rx:
                if rx.search(low):
                    return 1
        return 0

    def is_whitelisted(self, *texts: str) -> bool:
        return self.whitelist_level(texts) > 0

    def evaluate(self, target: str, text: str):
        """Yield (rule, matched_fragment) for every enabled rule matching *text* on *target*."""
        for r in self.rules:
            m = r.match(target, text)
            if m:
                yield r, m

    def yara_match_data(self, data: bytes) -> list[tuple[str, dict]]:
        if not self.yara_rules:
            return []
        try:
            return [(m.rule, dict(m.meta)) for m in self.yara_rules.match(data=data, timeout=20)]
        except Exception:
            return []

    def yara_match_file(self, path: str) -> list[tuple[str, dict]]:
        if not self.yara_rules:
            return []
        try:
            return [(m.rule, dict(m.meta)) for m in self.yara_rules.match(filepath=path, timeout=30)]
        except Exception:
            return []
