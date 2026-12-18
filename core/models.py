"""Plain data models shared between scanners, reports and UI."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

RISKS = ["INFO", "LOW", "MEDIUM", "HIGH"]
RISK_ORDER = {r: i for i, r in enumerate(RISKS)}

ACTIONS = ["created", "executed", "moved", "deleted", "plugged"]


<<<<<<< HEAD
def max_risk(*risks: str) -> str:
    best = ""
    for r in risks:
        if r and (not best or RISK_ORDER[r] > RISK_ORDER[best]):
            best = r
    return best


=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
@dataclass
class Finding:
    risk: str
    kind: str          # locale key suffix: file, jar, archive, process, download, event, extension, env, yara ...
    value: str         # identifier shown in a monospace badge (file name, flag, hash...)
    path: str
    rule_id: str
    rule_name: str
    matched: str
    target: str
    desc: dict = field(default_factory=dict)   # {"ru": "...", "en": "..."}
    sha256: str = ""
    source: str = ""
    ts: float = 0.0
<<<<<<< HEAD
    count: int = 1                              # how many hits were aggregated into this finding
    samples: list = field(default_factory=list)  # a few example entries (class names, files ...)
    context: str = ""                           # jar classification: client_mod | server_plugin | unknown
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Event:
    action: str        # one of ACTIONS
    path: str
    ts: float
    source: str = ""
    note: str = ""


@dataclass
class Account:
    launcher: str
    name: str
    uuid: str
    kind: str          # online | offline | unknown
    path: str
<<<<<<< HEAD
    source: str = ""   # file the profile was read from


@dataclass
class AccountSource:
    launcher: str
    path: str
    status: str        # found | missing | empty | error | unsupported
    count: int = 0
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


@dataclass
class ProcInfo:
    pid: int
    name: str
    cmdline: str
    risk: str = ""
<<<<<<< HEAD
    exe: str = ""
    category: str = "app"   # flagged | java | launcher | userloc | app | system
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


@dataclass
class ExtInfo:
    browser: str
    profile: str
    ext_id: str
    name: str
    version: str


@dataclass
class DownloadInfo:
    browser: str
    path: str
    url: str
    ts: float
<<<<<<< HEAD
    risk: str = ""
    suspicious: bool = False
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25


@dataclass
class SysCheck:
    key: str           # locale key suffix
    status: str        # ok | warn | info | na
    value: str = ""


@dataclass
class ScanResult:
    profile: str = "quick"
<<<<<<< HEAD
    target: str = ""
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    started: float = 0.0
    finished: float = 0.0
    findings: list[Finding] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)
    accounts: list[Account] = field(default_factory=list)
<<<<<<< HEAD
    account_sources: list[AccountSource] = field(default_factory=list)
=======
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
    processes: list[ProcInfo] = field(default_factory=list)
    extensions: list[ExtInfo] = field(default_factory=list)
    downloads: list[DownloadInfo] = field(default_factory=list)
    syschecks: list[SysCheck] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    scanned_files: int = 0
<<<<<<< HEAD
    scanned_archives: int = 0
    whitelisted: int = 0
    cancelled: bool = False
=======
    whitelisted: int = 0
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25

    def counts(self) -> dict[str, int]:
        c = {r: 0 for r in RISKS}
        for f in self.findings:
            c[f.risk] = c.get(f.risk, 0) + 1
        return c

    def verdict(self) -> str:
        c = self.counts()
        if c["HIGH"] >= 1:
            return "detected"
        if c["MEDIUM"] >= 1 or c["LOW"] >= 3:
            return "warning"
        return "clean"

<<<<<<< HEAD
    def top_risk(self) -> str:
        """HIGH / MEDIUM / LOW / CLEAN - used for the Discord embed colour."""
        c = self.counts()
        for r in ("HIGH", "MEDIUM", "LOW"):
            if c[r]:
                return r
        return "CLEAN"

    @property
    def duration(self) -> float:
        return max(0.0, (self.finished or 0) - (self.started or 0))

    def to_dict(self) -> dict[str, Any]:
        return {
            "profile": self.profile,
            "target": self.target,
            "started": self.started,
            "finished": self.finished,
            "duration_sec": round(self.duration, 2),
            "verdict": self.verdict(),
            "counts": self.counts(),
            "scanned_files": self.scanned_files,
            "scanned_archives": self.scanned_archives,
            "whitelisted_skipped": self.whitelisted,
            "cancelled": self.cancelled,
            "findings": [f.to_dict() for f in self.findings],
            "events": [asdict(e) for e in self.events],
            "accounts": [asdict(a) for a in self.accounts],
            "account_sources": [asdict(a) for a in self.account_sources],
=======
    def to_dict(self) -> dict[str, Any]:
        return {
            "profile": self.profile,
            "started": self.started,
            "finished": self.finished,
            "verdict": self.verdict(),
            "counts": self.counts(),
            "scanned_files": self.scanned_files,
            "whitelisted_skipped": self.whitelisted,
            "findings": [f.to_dict() for f in self.findings],
            "events": [asdict(e) for e in self.events],
            "accounts": [asdict(a) for a in self.accounts],
>>>>>>> b13f1acc7e6ef3c1f7451eaef17957d8c1cbdd25
            "processes": [asdict(p) for p in self.processes],
            "extensions": [asdict(x) for x in self.extensions],
            "downloads": [asdict(d) for d in self.downloads],
            "system_checks": [asdict(s) for s in self.syschecks],
            "errors": list(self.errors),
        }
