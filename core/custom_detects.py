"""Custom detections + whitelist: normalisation, validation, conversion to engine rules."""
from __future__ import annotations

import re
import uuid
from typing import Any

KINDS = ("keyword", "path", "extension", "mod", "process", "regex")
RISKS = ("HIGH", "MEDIUM", "LOW", "INFO")
MAX_LEN = 200
MIN_LEN = 3          # shorter keywords would match half of the disk

_TARGETS = {
    "keyword": ["filename", "entry", "package", "cmdline", "process", "name"],
    "path": ["path"],
    "extension": ["filename"],
    "mod": ["filename", "entry", "package", "name"],
    "process": ["process", "cmdline"],
    "regex": ["filename", "entry", "package", "path", "cmdline", "process", "name"],
}


def new_id() -> str:
    return uuid.uuid4().hex[:8]


def normalize(item: dict) -> dict:
    """Fill defaults so old / hand-edited configs keep working."""
    kind = item.get("kind") if item.get("kind") in KINDS else "keyword"
    risk = str(item.get("risk", "MEDIUM")).upper()
    return {
        "id": str(item.get("id") or new_id()),
        "pattern": str(item.get("pattern", "")).strip(),
        "kind": kind,
        "risk": risk if risk in RISKS else "MEDIUM",
        "enabled": bool(item.get("enabled", True)),
        "note": str(item.get("note", ""))[:200],
    }


def normalize_all(items: list[Any]) -> list[dict]:
    out, seen = [], set()
    for it in items or []:
        if not isinstance(it, dict):
            continue
        n = normalize(it)
        if not n["pattern"] or n["id"] in seen:
            continue
        seen.add(n["id"])
        out.append(n)
    return out


def validate(item: dict, existing: list[dict], editing_id: str = "") -> str:
    """Return '' if valid, otherwise a locale key suffix (custom.err.*)."""
    n = normalize(item)
    p = n["pattern"]
    if not p:
        return "empty"
    if len(p) > MAX_LEN:
        return "too_long"
    if n["kind"] == "extension":
        if not re.fullmatch(r"\.?[A-Za-z0-9_\-]{1,12}", p):
            return "bad_extension"
    elif n["kind"] == "regex":
        try:
            rx = re.compile(p, re.IGNORECASE)
        except re.error:
            return "bad_regex"
        if rx.search(""):
            return "regex_matches_empty"
    elif len(p) < MIN_LEN:
        return "too_short"
    for e in existing:
        if e.get("id") != editing_id and e.get("kind") == n["kind"] and e.get("pattern", "").lower() == p.lower():
            return "duplicate"
    return ""


def to_rule_dict(item: dict) -> dict | None:
    n = normalize(item)
    p = n["pattern"]
    if not p:
        return None
    kind = n["kind"]
    mode = "substr"
    if kind == "extension":
        mode = "endswith"
        if not p.startswith("."):
            p = "." + p
    elif kind == "regex":
        mode = "regex"
    elif kind in ("keyword", "mod", "process"):
        # token-boundary regex instead of a naive substring: "scaffold" must not hit "ScaffoldingBlock"
        mode = "regex"
        p = r"(?<![a-z0-9])" + re.escape(p.lower()) + r"(?![a-z])"
    return {
        "id": f"custom-{n['id']}",
        "name": f"Custom: {n['pattern']}",
        "risk": n["risk"],
        "targets": _TARGETS[kind],
        "mode": mode,
        "patterns": [p],
        "desc": {"ru": f"Пользовательский детект ({kind}): «{n['pattern']}»" + (f" — {n['note']}" if n["note"] else ""),
                 "en": f"Custom detection ({kind}): \"{n['pattern']}\"" + (f" — {n['note']}" if n["note"] else "")},
        "enabled": n["enabled"],
    }


def normalize_whitelist(items: list[Any]) -> list[str]:
    out: list[str] = []
    for w in items or []:
        s = str(w).strip().lower()
        if s and len(s) <= MAX_LEN and s not in out:
            out.append(s)
    return out


def validate_whitelist_entry(entry: str, existing: list[str]) -> str:
    s = entry.strip().lower()
    if not s:
        return "empty"
    if len(s) < 2:
        return "too_short"
    if len(s) > MAX_LEN:
        return "too_long"
    if s in existing:
        return "duplicate"
    return ""
