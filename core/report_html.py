"""Interactive, animated, self-contained HTML report (no external requests)."""
from __future__ import annotations

import html
from datetime import datetime
from pathlib import PurePath

from .config import APP_NAME, AUTHOR, AUTHOR_URL, VERSION
from .i18n import Translator
from .models import RISK_ORDER, ScanResult, max_risk

_FILE_KINDS = {"file", "jar", "archive", "download", "event", "yara"}

CSS = """
:root{--bg:#070b08;--bg2:#0d140f;--card:#121b15;--line:#1f3524;--txt:#d9f3d2;--mut:#7fa879;--lime:#39ff14;--green:#22c55e;
--HIGH:#ff4d4d;--MEDIUM:#ff9f0a;--LOW:#ffd60a;--INFO:#4fae5e;--mono:ui-monospace,'Cascadia Mono','JetBrains Mono',Consolas,monospace}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(1200px 500px at 80% -10%,#10301a55,transparent),var(--bg);color:var(--txt);
font:14px/1.5 'Segoe UI',Inter,system-ui,sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:28px 18px 60px}
a{color:var(--lime);text-decoration:none}a:hover{text-decoration:underline}
.mono{font-family:var(--mono)}.mut{color:var(--mut)}
header{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin-bottom:22px}
h1{margin:0;font-size:26px;color:var(--lime);letter-spacing:.3px}
.brand{display:inline-flex;gap:8px;align-items:center;border:1px solid var(--line);border-radius:999px;padding:6px 14px;background:var(--bg2);
transition:border-color .2s,box-shadow .2s,transform .2s;color:var(--txt)}
.brand:hover{border-color:var(--lime);box-shadow:0 0 18px #39ff1433;transform:translateY(-1px);text-decoration:none}
.dot{width:8px;height:8px;border-radius:50%;background:var(--lime);box-shadow:0 0 10px var(--lime)}
.hero{border:1px solid var(--c);border-radius:16px;padding:22px 24px;background:linear-gradient(135deg,var(--bg2),var(--card));
box-shadow:0 0 0 1px #0004,0 0 34px color-mix(in srgb,var(--c) 22%,transparent);animation:rise .6s both}
.hero .v{font-size:34px;font-weight:800;letter-spacing:2px;color:var(--c)}
.v-clean{--c:var(--lime)}.v-warning{--c:var(--LOW)}.v-detected{--c:var(--HIGH)}
.grid{display:grid;gap:12px;margin:16px 0}.g4{grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;animation:rise .6s both}
.stat b{display:block;font-size:28px;font-family:var(--mono)}
.stat.r-HIGH b{color:var(--HIGH)}.stat.r-MEDIUM b{color:var(--MEDIUM)}.stat.r-LOW b{color:var(--LOW)}.stat.r-INFO b{color:var(--INFO)}
.bar{height:8px;border-radius:6px;background:#0b130d;overflow:hidden;display:flex;margin-top:10px}
.bar i{display:block;height:100%;transform-origin:left;animation:grow .9s .2s both}
.meta{display:flex;flex-wrap:wrap;gap:8px 22px;color:var(--mut);font-size:12.5px;margin-top:12px}
h2{margin:34px 0 12px;font-size:18px;color:#a3ff12;border-bottom:1px solid var(--line);padding-bottom:6px}
.tools{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:10px 0;background:linear-gradient(var(--bg) 70%,transparent)}
input[type=search]{flex:1;min-width:200px;background:var(--card);border:1px solid var(--line);color:var(--txt);border-radius:10px;padding:9px 12px;outline:none;transition:border-color .2s,box-shadow .2s}
input[type=search]:focus{border-color:var(--lime);box-shadow:0 0 0 3px #39ff1422}
.chip,.btn{cursor:pointer;border:1px solid var(--line);background:var(--card);color:var(--txt);border-radius:999px;padding:6px 13px;font:inherit;font-size:12.5px;
transition:all .18s}
.chip:hover,.btn:hover{border-color:var(--lime);color:var(--lime);transform:translateY(-1px)}
.chip.on{background:var(--lime);color:#031004;border-color:var(--lime);font-weight:700}
.chip[data-r=HIGH].on{background:var(--HIGH);border-color:var(--HIGH)}.chip[data-r=MEDIUM].on{background:var(--MEDIUM);border-color:var(--MEDIUM)}
.chip[data-r=LOW].on{background:var(--LOW);border-color:var(--LOW)}.chip[data-r=INFO].on{background:var(--INFO);border-color:var(--INFO)}
.grp{background:var(--bg2);border:1px solid var(--line);border-radius:14px;margin:12px 0;overflow:hidden;opacity:0;transform:translateY(10px);transition:opacity .5s,transform .5s}
.grp.in{opacity:1;transform:none}
.grp>summary{list-style:none;cursor:pointer;padding:12px 16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.grp>summary::-webkit-details-marker{display:none}
.grp>summary::before{content:'▸';color:var(--lime);transition:transform .2s}.grp[open]>summary::before{transform:rotate(90deg)}
.fname{font-family:var(--mono);color:#a3ff12;font-weight:600;word-break:break-all}
.fpath{width:100%;font:11px var(--mono);color:var(--mut);padding-left:22px;word-break:break-all}
.badge{display:inline-block;border-radius:6px;padding:1px 8px;font-size:11px;font-weight:800;color:#050a06}
.b-HIGH{background:var(--HIGH)}.b-MEDIUM{background:var(--MEDIUM)}.b-LOW{background:var(--LOW)}.b-INFO{background:var(--INFO)}
.cnt{margin-left:auto;color:var(--mut);font-size:12px}
.f{border-top:1px solid var(--line);padding:12px 16px;animation:rise .35s both}
.f .top{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.val{font-family:var(--mono);background:#0a110c;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:#a3ff12;font-size:12.5px}
.f p{margin:6px 0 0}.smp{font:12px var(--mono);color:var(--mut);margin-top:6px;word-break:break-all}
.hash{font:11px var(--mono);color:var(--mut);margin-top:6px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;word-break:break-all}
.hide{display:none!important}
table{width:100%;border-collapse:collapse;background:var(--bg2);border:1px solid var(--line);border-radius:12px;overflow:hidden}
th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;font-size:12.5px}
th{color:#a3ff12;background:var(--card)}td.p{font-family:var(--mono);word-break:break-all}
tr:hover td{background:#16241a}
.err li{font:12px var(--mono);color:#ffb86b;margin:3px 0}
footer{margin-top:44px;padding-top:14px;border-top:1px solid var(--line);color:var(--mut);display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center}
.empty{padding:22px;text-align:center;color:var(--mut);border:1px dashed var(--line);border-radius:12px}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.grp{opacity:1;transform:none}}
@media print{.tools,.btn{display:none}body{background:#fff;color:#000}}
"""

JS = """
(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const q=$('#q'),chips=$$('.chip[data-r]'),shown=$('#shown'),empty=$('#nomatch');
const on=new Set(['HIGH','MEDIUM','LOW','INFO']);
function apply(){
  const t=(q.value||'').trim().toLowerCase();let n=0;
  $$('.f').forEach(f=>{const ok=on.has(f.dataset.risk)&&(!t||f.dataset.text.includes(t));f.classList.toggle('hide',!ok);if(ok)n++;});
  $$('.grp').forEach(g=>{g.classList.toggle('hide',!$$('.f:not(.hide)',g).length)});
  shown.textContent=n;empty.classList.toggle('hide',n>0);
}
chips.forEach(c=>c.onclick=()=>{const r=c.dataset.r;if(on.has(r)){on.delete(r);c.classList.remove('on')}else{on.add(r);c.classList.add('on')}apply()});
q&&q.addEventListener('input',apply);
$('#exp')&&($('#exp').onclick=()=>$$('.grp').forEach(g=>g.open=true));
$('#col')&&($('#col').onclick=()=>$$('.grp').forEach(g=>g.open=false));
$$('[data-copy]').forEach(b=>b.onclick=async()=>{try{await navigator.clipboard.writeText(b.dataset.copy);const o=b.textContent;b.textContent=b.dataset.ok;setTimeout(()=>b.textContent=o,1200)}catch(e){}});
const eq=$('#eq');eq&&eq.addEventListener('input',()=>{const t=eq.value.trim().toLowerCase();$$('#ev tbody tr').forEach(r=>r.classList.toggle('hide',!!t&&!r.dataset.text.includes(t)))});
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.05});
$$('.grp').forEach(g=>io.observe(g));
apply();
})();
"""


def _e(s) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def _group_key(f) -> tuple[str, str, str]:
    """(key, title, subtitle)"""
    if f.kind in _FILE_KINDS and f.path:
        real = f.path.split("!")[0]
        return real, PurePath(real.replace("\\", "/")).name or real, real
    return f"{f.kind}:{f.value}", f.value, f.kind


def to_html(res: ScanResult, tr: Translator) -> str:
    t = tr.t
    c = res.counts()
    v = res.verdict()
    total = max(sum(c.values()), 1)
    colors = {"HIGH": "var(--HIGH)", "MEDIUM": "var(--MEDIUM)", "LOW": "var(--LOW)", "INFO": "var(--INFO)"}
    bar = "".join(f"<i style='width:{c[r] / total * 100:.1f}%;background:{colors[r]}'></i>" for r in ("HIGH", "MEDIUM", "LOW", "INFO") if c[r])

    stats = "".join(
        f"<div class='stat r-{r}' style='animation-delay:{i * 70}ms'><span class='mut'>{r}</span><b>{c[r]}</b></div>"
        for i, r in enumerate(("HIGH", "MEDIUM", "LOW", "INFO")))
    stats += (f"<div class='stat'><span class='mut'>{_e(t('report.checked'))}</span><b>{res.scanned_files}</b>"
              f"<span class='mut'>{_e(t('report.archives'))}: {res.scanned_archives}</span></div>")

    # ---- findings grouped by file
    groups: dict[str, dict] = {}
    for f in res.findings:
        key, title, sub = _group_key(f)
        g = groups.setdefault(key, {"title": title, "sub": sub, "items": [], "risk": ""})
        g["items"].append(f)
        g["risk"] = max_risk(g["risk"], f.risk)
    blocks = []
    for g in sorted(groups.values(), key=lambda g: (-RISK_ORDER[g["risk"]], g["title"].lower())):
        items = []
        for f in sorted(g["items"], key=lambda f: -RISK_ORDER[f.risk]):
            text = " ".join([f.value, f.path, f.rule_id, f.rule_name, f.matched, tr.pick(f.desc), " ".join(f.samples)]).lower()
            ctx = f" <span class='mut'>· {_e(t('jarctx.' + f.context))}</span>" if f.context else ""
            cnt = f" <span class='badge b-INFO'>{_e(t('overview.count', n=f.count))}</span>" if f.count > 1 else ""
            smp = ""
            if f.samples:
                more = f.count - len(f.samples)
                smp = (f"<div class='smp'>{_e(t('report.samples'))}: " + ", ".join(_e(s) for s in f.samples)
                       + (f" … {_e(t('overview.more_samples', n=more))}" if more > 0 else "") + "</div>")
            hs = (f"<div class='hash'>SHA-256: <span>{_e(f.sha256)}</span>"
                  f"<button class='btn' data-copy='{_e(f.sha256)}' data-ok='{_e(t('report.copied'))}'>{_e(t('report.copy'))}</button></div>"
                  if f.sha256 else "")
            items.append(
                f"<article class='f' data-risk='{f.risk}' data-text='{_e(text)}'>"
                f"<div class='top'><span class='badge b-{f.risk}'>{f.risk}</span><b>{_e(t('kind.' + f.kind))}</b>"
                f"<span class='val'>{_e(f.value)}</span>{cnt}{ctx}</div>"
                f"<p>{_e(tr.pick(f.desc, f.rule_name))} <span class='mut'>({_e(t('overview.matched'))}: "
                f"<span class='mono'>{_e(f.matched)}</span> · {_e(t('target.' + f.target))} · {_e(f.rule_id)})</span></p>"
                f"{smp}{hs}</article>")
        blocks.append(
            f"<details class='grp' {'open' if RISK_ORDER[g['risk']] >= 2 else ''}><summary>"
            f"<span class='badge b-{g['risk']}'>{g['risk']}</span><span class='fname'>{_e(g['title'])}</span>"
            f"<span class='cnt'>{len(g['items'])}</span><div class='fpath'>{_e(g['sub'])}</div></summary>{''.join(items)}</details>")
    findings_html = "".join(blocks) or f"<div class='empty'>{_e(t('overview.empty'))}</div>"

    # ---- accounts / sources / events / system / errors
    acc_rows = "".join(
        f"<tr><td>{_e(a.launcher)}</td><td class='p'>{_e(a.name)}</td><td class='p'>{_e(a.uuid or '—')}</td>"
        f"<td>{_e(t('acc.kind.' + a.kind))}</td></tr>" for a in res.accounts)
    acc_html = (f"<table><thead><tr><th>{_e(t('acc.col.launcher'))}</th><th>{_e(t('acc.col.nick'))}</th><th>UUID</th>"
                f"<th>{_e(t('acc.col.type'))}</th></tr></thead><tbody>{acc_rows}</tbody></table>") if acc_rows else \
        f"<div class='empty'><b>{_e(t('acc.empty_title'))}</b><br>{_e(t('acc.empty_hint'))}</div>"
    src_rows = "".join(
        f"<tr><td>{_e(s.launcher)}</td><td class='p'>{_e(s.path)}</td><td>{_e(t('acc.src.' + s.status))}</td></tr>"
        for s in res.account_sources)
    src_html = (f"<table><tbody>{src_rows}</tbody></table>") if src_rows else ""
    ev_rows = "".join(
        f"<tr data-text='{_e((x.path + ' ' + x.source).lower())}'><td>{_e(t('action.' + x.action))}</td><td class='p'>{_e(x.path)}</td>"
        f"<td class='mono'>{_e(tr.format_dt(x.ts))}</td><td>{_e(x.source)}</td></tr>" for x in res.events[:1500])
    ev_html = (f"<input id='eq' type='search' placeholder='{_e(t('report.events_search'))}' style='margin-bottom:10px;width:100%'>"
               f"<table id='ev'><thead><tr><th>{_e(t('logs.col.action'))}</th><th>{_e(t('logs.col.path'))}</th>"
               f"<th>{_e(t('logs.col.time'))}</th><th>{_e(t('logs.col.source'))}</th></tr></thead><tbody>{ev_rows}</tbody></table>"
               ) if ev_rows else f"<div class='empty'>{_e(t('logs.empty'))}</div>"
    errs = "".join(f"<li>{_e(x)}</li>" for x in res.errors) or f"<li>{_e(t('report.none'))}</li>"

    chips = "".join(f"<button class='chip on' data-r='{r}'>{r}</button>" for r in ("HIGH", "MEDIUM", "LOW", "INFO"))
    gen = datetime.now().isoformat(timespec="seconds")
    return f"""<!doctype html>
<html lang="{tr.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="author" content="{AUTHOR}"><meta name="generator" content="{APP_NAME} {VERSION}"><meta name="author-url" content="{AUTHOR_URL}">
<title>{_e(t('report.title'))} — {APP_NAME}</title><style>{CSS}</style></head>
<body><div class="wrap">
<header><div><h1>{_e(t('report.title'))}</h1>
<div class="mut mono" style="font-size:12px">{APP_NAME} v{VERSION} · {_e(t('report.generated'))}: {_e(gen)}</div></div>
<a class="brand" href="{AUTHOR_URL}" target="_blank" rel="noopener noreferrer"><span class="dot"></span>{_e(t('report.author_line'))}</a></header>

<section class="hero v-{v}"><div class="v">{_e(t('verdict.' + v))}</div><div>{_e(t('verdict.' + v + '.text'))}</div>
<div class="bar" aria-hidden="true">{bar}</div>
<div class="meta"><span>{_e(t('report.profile'))}: <b>{_e(t('profile.' + res.profile))}</b></span>
{f"<span>{_e(t('report.target'))}: <b class='mono'>{_e(res.target)}</b></span>" if res.profile == 'custom' and res.target else ''}
<span>{_e(t('report.duration'))}: <b>{res.duration:.1f} s</b></span>
<span>{_e(t('report.whitelisted'))}: <b>{res.whitelisted}</b></span><span>{_e(t('report.errors_n'))}: <b>{len(res.errors)}</b></span></div></section>
<div class="grid g4">{stats}</div>

<h2>{_e(t('report.by_file'))}</h2>
<div class="tools"><input id="q" type="search" placeholder="{_e(t('report.search'))}" aria-label="{_e(t('report.search'))}">
{chips}<button class="btn" id="exp">{_e(t('report.expand'))}</button><button class="btn" id="col">{_e(t('report.collapse'))}</button>
<span class="mut">{_e(t('report.shown'))}: <b id="shown">0</b></span></div>
{findings_html}
<div id="nomatch" class="empty hide">{_e(t('report.no_match'))}</div>

<h2>{_e(t('report.accounts'))}</h2>{acc_html}
{f"<h2>{_e(t('report.sources'))}</h2>{src_html}" if src_html else ''}
<h2>{_e(t('report.events'))}</h2>{ev_html}
<h2>{_e(t('report.errors'))}</h2><ul class="err">{errs}</ul>

<footer><span>{APP_NAME} v{VERSION}</span>
<span><a href="{AUTHOR_URL}" target="_blank" rel="noopener noreferrer">{_e(t('report.author_line'))}</a> · <span class="mono">{AUTHOR_URL}</span>
<button class="btn" data-copy="{AUTHOR_URL}" data-ok="{_e(t('report.copied'))}">{_e(t('btn.copy_link'))}</button></span></footer>
</div><script>{JS}</script></body></html>"""
