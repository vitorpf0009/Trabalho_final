from dataclasses import dataclass, field
from typing import Optional


@dataclass
class FileEntry:
    path: str
    sha256: str
    kind: str  # "text" | "binary"


@dataclass
class Skill:
    id: str
    name: str
    source: str
    files: list = field(default_factory=list)
    texts: dict = field(default_factory=dict)
    declared_purpose: str = ""
    allowed_tools: list = field(default_factory=list)


@dataclass
class Finding:
    rule: str
    category: str
    severity: int
    file: str
    line: int
    evidence: str
    reason: str


@dataclass
class Report:
    skill: str
    source: str
    declared_purpose: str
    capabilities_requested: list
    capabilities_justified: list
    findings: list
    verdict: str
    confidence: float
    limitations: list
    sandbox: Optional[dict] = None
