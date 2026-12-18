"""Report export: JSON / TXT / HTML (all include author metadata)."""
from __future__ import annotations

<<<<<<< HEAD
=======
import html
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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
<<<<<<< HEAD
        cnt = f" ×{f.count}" if f.count > 1 else ""
        lines.append(f"[{f.risk}] {t('kind.' + f.kind)}: {f.value}{cnt}")
        lines.append(f"    {t('report.col.path')}: {f.path}")
        lines.append(f"    {t('report.col.why')}: {_why(tr, f)}")
        if f.samples:
            lines.append(f"    {t('report.samples')}: " + ", ".join(f.samples))
=======
        lines.append(f"[{f.risk}] {t('kind.' + f.kind)}: {f.value}")
        lines.append(f"    {t('report.col.path')}: {f.path}")
        lines.append(f"    {t('report.col.why')}: {_why(tr, f)}")
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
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


<<<<<<< HEAD
def to_html(res: ScanResult, tr: Translator) -> str:
    from .report_html import to_html as _to_html
    return _to_html(res, tr)
=======
_CSS = """
body{background:#090D0A;color:#D7F5CF;font-family:Segoe UI,Arial,sans-serif;margin:0;padding:24px}
.wrap{max-width:1100px;margin:auto}
h1{color:#39FF14;text-shadow:0 0 12px #39FF1488;margin:0 0 4px}
h2{color:#A3FF12;border-bottom:1px solid #1d3a22;padding-bottom:6px;margin-top:32px}
.mono,code{font-family:Cascadia Mono,Consolas,monospace}
.card{background:#141E17;border:1px solid #2b5a2f;border-radius:10px;padding:12px 14px;margin:10px 0}
.verdict{font-size:26px;font-weight:700;padding:16px;border-radius:12px;border:1px solid}
.v-clean{color:#39FF14;border-color:#39FF14;background:#0f2a12}
.v-warning{color:#FFD60A;border-color:#FFD60A;background:#2a2508}
.v-detected{color:#FF4D4D;border-color:#FF4D4D;background:#2a0f0f}
.badge{display:inline-block;padding:2px 8px;border-radius:6px;font-size:12px;font-weight:700;margin-right:6px}
.HIGH{background:#FF4D4D;color:#000}.MEDIUM{background:#FF9F0A;color:#000}.LOW{background:#FFD60A;color:#000}.INFO{background:#2d4a33;color:#bff5b0}
.val{background:#0b130d;border:1px solid #2b5a2f;border-radius:6px;padding:1px 6px;color:#A3FF12}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #1d3a22;padding:6px 8px;text-align:left;font-size:13px;vertical-align:top}
th{color:#A3FF12}
footer{margin-top:40px;padding-top:12px;border-top:1px solid #1d3a22;color:#7fae78}
a{color:#39FF14}
""".strip()


def to_html(res: ScanResult, tr: Translator) -> str:
    t, e = tr.t, html.escape
    c = res.counts()
    v = res.verdict()
    rows = []
    for f in res.findings:
        rows.append(
            f"<div class='card'><span class='badge {f.risk}'>{f.risk}</span>"
            f"<b>{e(t('kind.' + f.kind))}</b> <span class='val mono'>{e(f.value)}</span>"
            f"<div class='mono' style='font-size:12px;margin-top:6px;color:#9bc793'>{e(f.path)}</div>"
            f"<div style='margin-top:6px'>{e(_why(tr, f))}</div>"
            + (f"<div class='mono' style='font-size:11px;color:#7fae78'>SHA-256: {e(f.sha256)}</div>" if f.sha256 else "")
            + "</div>")
    ev_rows = "".join(
        f"<tr><td>{e(t('action.' + x.action))}</td><td class='mono'>{e(x.path)}</td>"
        f"<td class='mono'>{e(tr.format_dt(x.ts))}</td><td>{e(x.source)}</td></tr>" for x in res.events[:1000])
    acc_rows = "".join(
        f"<tr><td>{e(a.launcher)}</td><td class='mono'>{e(a.name)}</td><td class='mono'>{e(a.uuid)}</td>"
        f"<td>{e(t('acc.kind.' + a.kind))}</td></tr>" for a in res.accounts)
    errs = "".join(f"<li class='mono'>{e(x)}</li>" for x in res.errors) or f"<li>{e(t('report.none'))}</li>"
    meta = _meta(tr)
    return f"""<!doctype html>
<html lang="{tr.lang}"><head><meta charset="utf-8">
<meta name="author" content="{AUTHOR}"><meta name="generator" content="{APP_NAME} {VERSION}">
<meta name="author-url" content="{AUTHOR_URL}">
<title>{e(t('report.title'))} — {APP_NAME}</title><style>{_CSS}</style></head>
<body><div class="wrap">
<h1>{e(t('report.title'))}</h1>
<div class="mono" style="color:#7fae78">{APP_NAME} {VERSION} · {e(t('report.generated'))}: {e(meta['generated'])} · {e(t('profile.' + res.profile))}</div>
<h2>{e(t('report.verdict'))}</h2>
<div class="verdict v-{v}">{e(t('verdict.' + v))}</div>
<p>{e(t('verdict.' + v + '.text'))}</p>
<p><span class="badge HIGH">HIGH {c['HIGH']}</span><span class="badge MEDIUM">MEDIUM {c['MEDIUM']}</span>
<span class="badge LOW">LOW {c['LOW']}</span><span class="badge INFO">INFO {c['INFO']}</span></p>
<h2>{e(t('report.findings'))}</h2>{''.join(rows) or '<p>' + e(t('report.none')) + '</p>'}
<h2>{e(t('report.accounts'))}</h2>
<table><tr><th>{e(t('acc.col.launcher'))}</th><th>{e(t('acc.col.nick'))}</th><th>UUID</th><th>{e(t('acc.col.type'))}</th></tr>{acc_rows}</table>
<h2>{e(t('report.events'))}</h2>
<table><tr><th>{e(t('logs.col.action'))}</th><th>{e(t('logs.col.path'))}</th><th>{e(t('logs.col.time'))}</th><th>{e(t('logs.col.source'))}</th></tr>{ev_rows}</table>
<h2>{e(t('report.errors'))}</h2><ul>{errs}</ul>
<footer><a href="{AUTHOR_URL}" target="_blank" rel="noopener noreferrer">{e(t('report.author_line'))}</a> · {AUTHOR_URL}</footer>
</div></body></html>"""
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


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
