"""Running processes + launch arguments + read-only system diagnostics."""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from pathlib import Path

<<<<<<< HEAD
from core.models import Finding, ProcInfo, max_risk
=======
from core.models import RISK_ORDER, Finding, ProcInfo
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
from core.utils import IS_WIN, run_cmd
from .base import ScanContext
from .paths import APPDATA, HOME


<<<<<<< HEAD
SYSTEM_NAMES = {
    "system", "system idle process", "registry", "smss.exe", "csrss.exe", "wininit.exe", "services.exe", "lsass.exe",
    "winlogon.exe", "svchost.exe", "fontdrvhost.exe", "dwm.exe", "conhost.exe", "runtimebroker.exe", "sihost.exe",
    "taskhostw.exe", "ctfmon.exe", "searchhost.exe", "searchindexer.exe", "startmenuexperiencehost.exe",
    "textinputhost.exe", "shellexperiencehost.exe", "dllhost.exe", "audiodg.exe", "spoolsv.exe", "wudfhost.exe",
    "lsaiso.exe", "memory compression", "secure system", "securityhealthservice.exe", "msmpeng.exe", "nissrv.exe",
    "wmiprvse.exe", "dasHost.exe".lower(), "backgroundtaskhost.exe", "applicationframehost.exe", "unsecapp.exe",
    "systemsettings.exe", "smartscreen.exe", "securityhealthsystray.exe", "widgets.exe", "crossdeviceservice.exe",
    "systemd", "kthreadd", "kworker", "dbus-daemon", "rcu_sched",
}
LAUNCHER_HINTS = ("minecraft", "prism", "modrinth", "curseforge", "atlauncher", "tlauncher", "multimc", "lunar",
                  "badlion", "feather", "technic", "gdlauncher")
USER_LOC_HINTS = ("\\downloads\\", "\\desktop\\", "\\appdata\\local\\temp\\", "\\temp\\", "\\documents\\",
                  "/downloads/", "/desktop/", "/tmp/")


def categorise(name: str, exe: str, cmd: str, flagged: bool) -> str:
    n, e = name.lower(), (exe or "").lower().replace("/", "\\")
    if flagged:
        return "flagged"
    if re.search(r"(^|[\\/])javaw?(\.exe)?(\s|$)", cmd.lower()) or n in ("java", "java.exe", "javaw.exe", "javaw"):
        return "java"
    if any(h in n or h in e for h in LAUNCHER_HINTS):
        return "launcher"
    win = os.environ.get("SystemRoot", "C:\\Windows").lower()
    if (e and IS_WIN and e.startswith(win.replace("/", "\\"))) or (not e and n in SYSTEM_NAMES) or n in SYSTEM_NAMES \
            and (not e or e.startswith(win)):
        return "system"
    if any(h in e for h in USER_LOC_HINTS):
        return "userloc"
    return "app"


def list_processes(ctx: ScanContext) -> list[tuple[int, str, str, str]]:
    """(pid, name, cmdline, exe path)"""
    try:
        import psutil  # type: ignore
        out = []
        for p in psutil.process_iter(["pid", "name", "cmdline", "exe"]):
            try:
                i = p.info
                out.append((i["pid"], i["name"] or "", " ".join(i["cmdline"] or []), i.get("exe") or ""))
=======
def list_processes(ctx: ScanContext) -> list[tuple[int, str, str]]:
    try:
        import psutil  # type: ignore
        out = []
        for p in psutil.process_iter(["pid", "name", "cmdline"]):
            try:
                out.append((p.info["pid"], p.info["name"] or "", " ".join(p.info["cmdline"] or [])))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return out
    except ImportError:
        pass
    out = []
    if not IS_WIN and Path("/proc").is_dir():
        for d in Path("/proc").iterdir():
            if not d.name.isdigit():
                continue
            try:
                cmd = (d / "cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace").strip()
                name = (d / "comm").read_text(errors="replace").strip()
<<<<<<< HEAD
                try:
                    exe = os.readlink(d / "exe")
                except OSError:
                    exe = ""
                out.append((int(d.name), name, cmd, exe))
=======
                out.append((int(d.name), name, cmd))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
            except (OSError, ValueError):
                continue
        return out
    if IS_WIN:
        raw = run_cmd(["powershell", "-NoProfile", "-Command",
<<<<<<< HEAD
                       "Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine,ExecutablePath "
                       "| ConvertTo-Json -Compress"], timeout=40)
=======
                       "Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine | ConvertTo-Json -Compress"],
                      timeout=30)
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        try:
            data = json.loads(raw)
            if isinstance(data, dict):
                data = [data]
<<<<<<< HEAD
            return [(int(x.get("ProcessId") or 0), x.get("Name") or "", x.get("CommandLine") or "",
                     x.get("ExecutablePath") or "") for x in data]
=======
            return [(int(x.get("ProcessId") or 0), x.get("Name") or "", x.get("CommandLine") or "") for x in data]
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
        except ValueError:
            ctx.error("Process list unavailable (install psutil for best results)")
    else:
        raw = run_cmd(["ps", "-eo", "pid,comm,args"])
        for line in raw.splitlines()[1:]:
            parts = line.split(None, 2)
            if len(parts) >= 2 and parts[0].isdigit():
<<<<<<< HEAD
                out.append((int(parts[0]), parts[1], parts[2] if len(parts) > 2 else "", ""))
=======
                out.append((int(parts[0]), parts[1], parts[2] if len(parts) > 2 else ""))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    return out


def scan_processes(ctx: ScanContext) -> None:
    ctx.progress("Processes")
<<<<<<< HEAD
    for pid, name, cmd, exe in list_processes(ctx)[:3000]:
        ctx.check_cancel()
        before = len(ctx.result.findings)
        shown = exe or name
        ctx.check("process", name, kind="process", value=name, path=cmd[:300] or shown, source=f"PID {pid}")
        is_java = bool(re.search(r"(^|[\\/])javaw?(\.exe)?(\s|$)", cmd.lower())) or name.lower() in (
            "java", "javaw.exe", "java.exe", "javaw")
        if is_java:
            ctx.check("cmdline", cmd, kind="process", value=name, path=cmd[:300], source=f"PID {pid}")
            low = cmd.lower()
            if any(k in low for k in ("minecraft", "fabric", "forge", "quilt")):
=======
    procs = list_processes(ctx)
    for pid, name, cmd in procs:
        ctx.check_cancel()
        before = len(ctx.result.findings)
        ctx.check("process", name, kind="process", value=name, path=cmd[:300] or name, source=f"PID {pid}")
        is_java = bool(re.search(r"(^|[\\/])javaw?(\.exe)?(\s|$)", cmd.lower())) or name.lower() in ("java", "javaw.exe", "java.exe", "javaw")
        if is_java:
            ctx.check("cmdline", cmd, kind="process", value=name, path=cmd[:300], source=f"PID {pid}")
            if "minecraft" in cmd.lower() or "net.minecraft" in cmd.lower() or "fabric" in cmd.lower() or "forge" in cmd.lower():
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
                ctx.add_finding(Finding(
                    risk="INFO", kind="process", value=f"{name} [{pid}]", path=cmd[:300], rule_id="info-minecraft-running",
                    rule_name="Minecraft running", matched="java", target="process",
                    desc={"ru": "Запущен процесс Java с Minecraft.", "en": "A Java process running Minecraft."},
                    source=f"PID {pid}"))
<<<<<<< HEAD
        risk = ""
        for f in ctx.result.findings[before:]:
            if f.risk != "INFO" or not risk:
                risk = max_risk(risk, f.risk)
        flagged = bool(risk) and risk != "INFO"
        ctx.add_process(ProcInfo(pid, name, cmd[:600], risk, exe, categorise(name, exe, cmd, flagged)))
=======
        if is_java or len(ctx.result.findings) > before:
            risk = ""
            for f in ctx.result.findings[before:]:
                if not risk or RISK_ORDER[f.risk] > RISK_ORDER[risk]:
                    risk = f.risk
            ctx.add_process(ProcInfo(pid, name, cmd, risk))
    # also keep a short list of non-java processes for the table (names only, capped)
    shown = {p.pid for p in ctx.result.processes}
    for pid, name, cmd in procs:
        if pid not in shown and len(ctx.result.processes) < 400:
            ctx.add_process(ProcInfo(pid, name, cmd[:300], ""))
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


def env_checks(ctx: ScanContext) -> None:
    ctx.progress("System checks")
    ctx.add_syscheck("os", "info", f"{sys.platform} / {os.name}")
    java = shutil.which("java") or shutil.which("javaw")
    ctx.add_syscheck("java", "info" if java else "na", java or "")
    for var in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS", "CLASSPATH"):
        val = os.environ.get(var, "")
        if not val:
            ctx.add_syscheck(f"env_{var}", "ok", "—")
            continue
        status = "warn" if "-javaagent" in val or "-Xbootclasspath" in val else "info"
        ctx.add_syscheck(f"env_{var}", status, val[:200])
        ctx.check("cmdline", f"{var}={val}", kind="env", value=var, path=val[:300], source="env")
    if IS_WIN:
        windows_checks(ctx)
    else:
        autostart = [HOME / ".config/autostart", Path("/etc/xdg/autostart")]
        for d in autostart:
            try:
                for f in d.glob("*.desktop"):
                    txt = f.read_text(errors="replace")
                    ctx.check("filename", f.name, kind="env", value=f.name, path=str(f), source="autostart")
                    ctx.check("cmdline", txt, kind="env", value=f.name, path=str(f), source="autostart")
            except OSError:
                continue


def windows_checks(ctx: ScanContext) -> None:
    for svc in ("SysMain", "EventLog", "DPS", "PcaSvc", "Schedule"):
        out = run_cmd(["sc", "query", svc], timeout=10)
        m = re.search(r"STATE\s*:\s*\d+\s+(\w+)", out)
        state = m.group(1) if m else "UNKNOWN"
        ctx.add_syscheck(f"svc_{svc}", "ok" if state == "RUNNING" else ("na" if state == "UNKNOWN" else "warn"), state)
    try:
        import winreg  # type: ignore
        for hive, hname in ((winreg.HKEY_CURRENT_USER, "HKCU"), (winreg.HKEY_LOCAL_MACHINE, "HKLM")):
            try:
                with winreg.OpenKey(hive, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
                    i = 0
                    while True:
                        try:
                            n, v, _ = winreg.EnumValue(k, i)
                        except OSError:
                            break
                        i += 1
                        ctx.add_syscheck("autostart", "info", f"{hname}: {n} = {v}"[:260])
                        ctx.check("cmdline", str(v), kind="env", value=n, path=str(v)[:300], source=f"{hname} Run")
                        ctx.check("filename", Path(str(v).strip('"').split('"')[0]).name, kind="env", value=n,
                                  path=str(v)[:300], source=f"{hname} Run")
            except OSError:
                continue
    except ImportError:
        pass


def run(ctx: ScanContext) -> None:
    scan_processes(ctx)
    env_checks(ctx)
