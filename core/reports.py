"""Report export: JSON / TXT / HTML (all include author metadata)."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .config import APP_NAME, AUTHOR, AUTHOR_URL, VERSION
from .i18n import Translator
from .models import ACTIONS, ScanResult


def _meta(tr: Translator) -> dict:
    return {"tool": APP_NAME, "version": VERSION, "author": AUTHOR, "author_url": AUTHOR_URL,
            "generated": datetime.now().isoformat(timespec="seconds"), "language": tr.lang}


def _why(tr: Translator, f) -> str:
    base = tr.pick(f.desc, f.rule_name)
    tgt = tr.t(f"target.{f.target}")
    return f"{base} [{tr.t('overview.matched')}: «{f.matched}» · {tgt}]"


def to_json(res: ScanResult, tr: Translator) -> str:
    d = res.to_dict()
    d["meta"] = _meta(tr)
    for f in d["findings"]:
        f["explanation"] = tr.pick(f["desc"])
    return json.dumps(d, ensure_ascii=False, indent=2)


def to_txt(res: ScanResult, tr: Translator) -> str:
    t, m = tr.t, _meta(tr)
    c = res.counts()
    lines = [f"{t('report.title')} — {APP_NAME} {VERSION}",
             f"{t('report.author_line')} — {AUTHOR_URL}",
             f"{t('report.generated')}: {tr.format_dt(datetime.now().timestamp())}",
             f"{t('report.profile')}: {t('profile.' + res.profile)}",
             f"{t('report.verdict')}: {t('verdict.' + res.verdict())}",
             f"HIGH={c['HIGH']} MEDIUM={c['MEDIUM']} LOW={c['LOW']} INFO={c['INFO']}",
             "", f"== {t('report.findings')} =="]
    if not res.findings:
        lines.append(t("report.none"))
    for f in res.findings:
        cnt = f" ×{f.count}" if f.count > 1 else ""
        lines.append(f"[{f.risk}] {t('kind.' + f.kind)}: {f.value}{cnt}")
        lines.append(f"    {t('report.col.path')}: {f.path}")
        lines.append(f"    {t('report.col.why')}: {_why(tr, f)}")
        if f.samples:
            lines.append(f"    {t('report.samples')}: " + ", ".join(f.samples))
        if f.sha256:
            lines.append(f"    SHA-256: {f.sha256}")
    lines += ["", f"== {t('report.accounts')} =="]
    for a in res.accounts or []:
        lines.append(f"{a.launcher}: {a.name}  {a.uuid}  ({t('acc.kind.' + a.kind)})")
    if not res.accounts:
        lines.append(t("report.none"))
    lines += ["", f"== {t('report.events')} =="]
    for e in res.events[:1000]:
        lines.append(f"{tr.format_dt(e.ts)} | {t('action.' + e.action)} | {e.path} | {e.source}")
    lines += ["", f"== {t('report.errors')} =="]
    lines += res.errors or [t("report.none")]
    lines += ["", f"-- {m['author']} · {m['author_url']}"]
    return "\n".join(lines)


def to_html(res: ScanResult, tr: Translator) -> str:
    from .report_html import to_html as _to_html
    return _to_html(res, tr)


def export(res: ScanResult, tr: Translator, path: str) -> str:
    ext = Path(path).suffix.lower()
    if ext == ".json":
        data = to_json(res, tr)
    elif ext == ".txt":
        data = to_txt(res, tr)
    else:
        if ext not in (".html", ".htm"):
            path += ".html"
        data = to_html(res, tr)
    Path(path).write_text(data, encoding="utf-8")
    return path
