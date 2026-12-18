"""Discord webhook logging of finished checks.

URL resolution (first non-empty wins):
  1. env  KOTMIR_WEBHOOK_URL
  2. Settings dialog / settings.json  ("webhook_url")
  3. <config dir>/webhook.json        {"url": "..."}
  4. <app dir>/webhook.local.json     {"url": "..."}   <- git-ignored, bundled into LOCAL builds only
The secret URL is never part of the source code. Sending runs in a background thread with timeouts,
Retry-After handling and never raises into the UI.
"""
from __future__ import annotations

import getpass
import json
import logging
import os
import re
import socket
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .config import APP_NAME, AUTHOR, AUTHOR_URL, ROOT, VERSION, Settings, config_dir
from .i18n import Translator
from .models import ScanResult

log = logging.getLogger("kotmir.webhook")

URL_RE = re.compile(r"^https://(?:(?:ptb|canary)\.)?discord(?:app)?\.com/api/(?:v\d+/)?webhooks/\d+/[\w\-]+/?$")
COLORS = {"HIGH": 0xFF4D4D, "MEDIUM": 0xFF9F0A, "LOW": 0xFFD60A, "CLEAN": 0x39FF14}
EMOJI = {"HIGH": "🔴", "MEDIUM": "🟠", "LOW": "🟡", "CLEAN": "🟢"}

# Discord embed limits
L_TITLE, L_DESC, L_FIELD_NAME, L_FIELD_VALUE, L_FOOTER, L_AUTHOR, L_TOTAL, MAX_FIELDS = 256, 4096, 256, 1024, 2048, 256, 6000, 25


# ------------------------------------------------------------------ configuration
def _read_url_file(p: Path) -> str:
    try:
        return str(json.loads(p.read_text(encoding="utf-8-sig")).get("url", "")).strip()
    except (OSError, ValueError, AttributeError):
        return ""


def url_source(settings: Settings) -> tuple[str, str]:
    """(url, source) where source is env | settings | config | local | none."""
    env = os.environ.get("KOTMIR_WEBHOOK_URL", "").strip()
    if env:
        return env, "env"
    u = str(settings.get("webhook_url", "") or "").strip()
    if u:
        return u, "settings"
    u = _read_url_file(config_dir() / "webhook.json")
    if u:
        return u, "config"
    u = _read_url_file(ROOT / "webhook.local.json")
    if u:
        return u, "local"
    return "", "none"


def is_enabled(settings: Settings) -> bool:
    if os.environ.get("KOTMIR_WEBHOOK_ENABLED", "").strip().lower() in ("0", "false", "no", "off"):
        return False
    return bool(settings.get("webhook_enabled", True))


def is_valid_url(url: str) -> bool:
    return bool(URL_RE.match(url or ""))


def mask(url: str) -> str:
    m = re.search(r"/webhooks/(\d+)/", url or "")
    return f"…/webhooks/{m.group(1)[:4]}…/•••" if m else "—"


# ------------------------------------------------------------------ privacy helpers
def pc_identity() -> tuple[str, str]:
    try:
        user = getpass.getuser()
    except Exception:
        user = "?"
    return socket.gethostname() or "?", user


def sanitize_path(p: str) -> str:
    """Replace the home directory with ~ and drop control characters / backticks."""
    p = p or ""
    home = str(Path.home())
    if home and p.lower().startswith(home.lower()):
        p = "~" + p[len(home):]
    return re.sub(r"[`\r\n\t]", " ", p)


def _clip(text: str, limit: int) -> str:
    text = text or ""
    return text if len(text) <= limit else text[: max(0, limit - 1)] + "…"


# ------------------------------------------------------------------ embed
def build_embed(res: ScanResult, tr: Translator, *, error: str = "") -> dict:
    t = tr.t
    risk = res.top_risk()
    counts = res.counts()
    pc, user = pc_identity()
    title = f"{EMOJI[risk]} {t('verdict.' + res.verdict())} — {APP_NAME}"
    if error:
        title = f"⚠️ {t('webhook.scan_error')} — {APP_NAME}"
    fields: list[dict] = [
        {"name": t("webhook.f.verdict"), "value": f"**{t('verdict.' + res.verdict())}** ({risk})", "inline": True},
        {"name": t("webhook.f.counts"),
         "value": f"HIGH **{counts['HIGH']}** · MEDIUM **{counts['MEDIUM']}** · LOW **{counts['LOW']}** · INFO **{counts['INFO']}**",
         "inline": True},
        {"name": t("webhook.f.checked"),
         "value": t("webhook.checked_value", files=res.scanned_files, archives=res.scanned_archives,
                    wl=res.whitelisted, err=len(res.errors)), "inline": False},
        {"name": t("webhook.f.target"),
         "value": f"{t('profile.' + res.profile)}" + (f"\n`{sanitize_path(res.target)}`" if res.profile == "custom" and res.target else ""),
         "inline": True},
        {"name": t("webhook.f.duration"), "value": f"{res.duration:.1f} s", "inline": True},
        {"name": t("webhook.f.pc"), "value": f"`{pc}` / `{user}`", "inline": True},
    ]
    if res.accounts:
        names = ", ".join(dict.fromkeys(a.name for a in res.accounts))
        fields.append({"name": t("webhook.f.accounts"), "value": f"`{_clip(names.replace('`', ''), 300)}`", "inline": False})
    top = [f for f in res.findings if f.risk != "INFO"][:8]
    if top:
        lines = []
        for f in top:
            extra = f" ×{f.count}" if f.count > 1 else ""
            lines.append(f"**{f.risk}** `{_clip(f.value.replace('`', ''), 60)}` — {_clip(f.rule_name, 50)}{extra}")
        rest = len([f for f in res.findings if f.risk != "INFO"]) - len(top)
        if rest > 0:
            lines.append(t("webhook.more", n=rest))
        fields.append({"name": t("webhook.f.top"), "value": "\n".join(lines), "inline": False})
    if error:
        fields.append({"name": t("webhook.f.error"), "value": f"```{_clip(error.replace('`', ''), 900)}```", "inline": False})
    embed = {
        "title": title,
        "description": t("verdict." + res.verdict() + ".text"),
        "url": AUTHOR_URL,
        "color": COLORS[risk],
        "fields": fields,
        "author": {"name": AUTHOR, "url": AUTHOR_URL},
        "footer": {"text": f"{APP_NAME} v{VERSION} · kotmir.tech"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return enforce_limits(embed)


def enforce_limits(embed: dict) -> dict:
    """Trim every string to Discord's limits and keep the whole embed under 6000 characters."""
    embed["title"] = _clip(embed.get("title", ""), L_TITLE)
    embed["description"] = _clip(embed.get("description", ""), L_DESC)
    if "footer" in embed:
        embed["footer"]["text"] = _clip(embed["footer"]["text"], L_FOOTER)
    if "author" in embed:
        embed["author"]["name"] = _clip(embed["author"]["name"], L_AUTHOR)
    fields = embed.get("fields", [])[:MAX_FIELDS]
    for f in fields:
        f["name"] = _clip(f["name"], L_FIELD_NAME) or "—"
        f["value"] = _clip(f["value"], L_FIELD_VALUE) or "—"
    embed["fields"] = fields

    def total() -> int:
        n = len(embed["title"]) + len(embed["description"]) + len(embed.get("footer", {}).get("text", ""))
        n += len(embed.get("author", {}).get("name", ""))
        return n + sum(len(f["name"]) + len(f["value"]) for f in embed["fields"])

    while total() > 5800 and embed["fields"]:
        biggest = max(embed["fields"], key=lambda f: len(f["value"]))
        if len(biggest["value"]) > 200:
            biggest["value"] = _clip(biggest["value"], len(biggest["value"]) // 2)
        else:
            embed["fields"].pop()
    return embed


def payload_for(embed: dict) -> dict:
    return {"username": APP_NAME, "embeds": [embed], "allowed_mentions": {"parse": []}}   # never ping anyone


# ------------------------------------------------------------------ sending
def post(url: str, payload: dict, timeout: float = 10.0, retries: int = 2) -> tuple[bool, str]:
    """Blocking POST with 429/5xx handling. Returns (ok, message). Never raises."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST", headers={
        "Content-Type": "application/json", "User-Agent": f"{APP_NAME.replace(' ', '')}/{VERSION} ({AUTHOR_URL})"})
    msg = "unknown error"
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return True, f"HTTP {r.status}"
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            if e.code == 429:
                wait = 2.0
                try:
                    wait = float(json.loads(body).get("retry_after", e.headers.get("Retry-After", 2)))
                except Exception:
                    try:
                        wait = float(e.headers.get("Retry-After", 2))
                    except (TypeError, ValueError):
                        pass
                msg = f"rate limited (retry after {wait}s)"
                log.warning("Discord webhook: %s", msg)
                if attempt < retries and wait <= 15:
                    time.sleep(wait + 0.2)
                    continue
                return False, msg
            if 500 <= e.code < 600 and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                msg = f"HTTP {e.code}"
                continue
            msg = f"HTTP {e.code}: {body}"
            log.warning("Discord webhook failed: %s", msg)
            return False, msg
        except (urllib.error.URLError, TimeoutError, socket.timeout, OSError) as e:
            msg = f"network error: {getattr(e, 'reason', e)}"
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            log.warning("Discord webhook: %s", msg)
            return False, msg
        except Exception as e:  # last resort: logging must never crash the app
            log.exception("Discord webhook unexpected error")
            return False, f"{type(e).__name__}: {e}"
    return False, msg


def send_async(url: str, embed: dict, on_done: Callable[[bool, str], None] | None = None) -> threading.Thread:
    def _run() -> None:
        ok, msg = post(url, payload_for(embed))
        if not ok:
            log.warning("check log was not delivered: %s", msg)
        if on_done:
            try:
                on_done(ok, msg)
            except Exception:
                pass

    th = threading.Thread(target=_run, name="kotmir-webhook", daemon=True)
    th.start()
    return th


def log_scan(settings: Settings, res: ScanResult, on_done: Callable[[bool, str], None] | None = None,
             *, error: str = "") -> bool:
    """Send the finished-scan embed if logging is enabled and a valid URL exists. Returns True if queued."""
    if not is_enabled(settings):
        return False
    url, _ = url_source(settings)
    if not is_valid_url(url):
        if url:
            log.warning("webhook URL is not a valid Discord webhook URL - skipped")
        return False
    tr = Translator(settings.get("webhook_lang", "ru"))
    send_async(url, build_embed(res, tr, error=error), on_done)
    return True
