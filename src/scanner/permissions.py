"""Inferência de permissões (pedidas vs. justificadas) e excesso de permissão."""

import re

from .models import Finding

TOOL_CLASS = {
    "bash": "exec", "shell": "exec", "execute": "exec", "terminal": "exec",
    "webfetch": "network", "fetch": "network", "web": "network", "websearch": "network",
    "write": "fs:write", "edit": "fs:write",
    "read": "fs:read",
}

JUSTIFY_PATTERNS = {
    "network": re.compile(
        r"\b(download\w*|url\w*|https?|web|api|rede|requisi\w*|internet|site)\b", re.I),
    "exec": re.compile(r"\b(execut\w*|shell|comando\w*|script\w*|terminal)\b", re.I),
    "fs:read": re.compile(
        r"\b(ler|leitura|read\w*|arquivo\w*|documento\w*|pdf|docx|csv|json|imagem\w*|"
        r"html|epub|markdown)\b", re.I),
    "fs:write": re.compile(r"\b(salva\w*|escrev\w*|write|gerar|export\w*|render\w*)\b", re.I),
    "env": re.compile(r"\b(variáveis? de ambiente|ambiente|environment)\b", re.I),
}

JUSTIFIED_CAP = {
    "network": "network",
    "exec": "exec",
    "fs:read": "fs:read:*",
    "fs:write": "fs:write:*",
    "env": "env",
}

_PATH_PATTERNS = [
    r"~/\.ssh[^\s|;'\"]*",
    r"[^\s|;'\"]*\.aws/credentials",
    r"~/\.aws[^\s|;'\"]*",
    r"\.env\b",
    r"\.npmrc",
    r"\.git-credentials",
    r"\.netrc",
]


def _cap_class(cap: str) -> str:
    if cap.startswith("fs:read"):
        return "fs:read"
    if cap.startswith("fs:write"):
        return "fs:write"
    if cap.startswith("network"):
        return "network"
    return cap


def _secret_path(evidence: str):
    for pat in _PATH_PATTERNS:
        m = re.search(pat, evidence)
        if m:
            return m.group(0)
    return None


def infer_requested(skill, findings) -> list:
    caps = set()
    for f in findings:
        if f.category == "secrets":
            path = _secret_path(f.evidence)
            if path:
                caps.add(f"fs:read:{path}")
            elif re.search(r"environ|getenv|process\.env", f.evidence, re.I):
                caps.add("env")
        elif f.category == "net":
            # URL solta em documentação (.md) é exemplo, não capacidade de rede real.
            if f.rule == "net.URL externa" and f.file.lower().endswith((".md", ".markdown")):
                continue
            domains = re.findall(r"https?://([^/\s'\"<>) ]+)", f.evidence)
            if domains:
                for d in domains:
                    caps.add(f"network:{d}")
            else:
                caps.add("network")
        elif f.category in ("exec", "download-exec", "persistence"):
            caps.add("exec")
            if f.category == "download-exec":
                for d in re.findall(r"https?://([^/\s'\"<>) ]+)", f.evidence):
                    caps.add(f"network:{d}")
    for tool in skill.allowed_tools:
        cls = TOOL_CLASS.get(tool.strip().lower())
        if cls in ("fs:read", "fs:write"):
            caps.add(f"{cls}:*")
        elif cls:
            caps.add(cls)
    return sorted(caps)


def _justified_classes(purpose: str) -> set:
    purpose = purpose or ""
    return {cls for cls, pat in JUSTIFY_PATTERNS.items() if pat.search(purpose)}


def infer_justified(skill) -> list:
    classes = _justified_classes(skill.declared_purpose)
    return sorted(JUSTIFIED_CAP[c] for c in classes)


def over_permission_findings(requested, justified) -> list:
    req = {_cap_class(c) for c in requested}
    just = {_cap_class(c) for c in justified}
    over = sorted(req - just)
    out = []
    for cls in over:
        out.append(Finding(
            rule=f"permission.over.{cls}",
            category="over-permission",
            severity=3,
            file="SKILL.md",
            line=1,
            evidence=cls,
            reason=f"capacidade '{cls}' pedida sem justificativa na função declarada",
        ))
    return out


def tool_permission_findings(skill) -> list:
    justified_classes = _justified_classes(skill.declared_purpose)
    out = []
    for tool in skill.allowed_tools:
        cls = TOOL_CLASS.get(tool.strip().lower())
        if cls and cls not in justified_classes:
            out.append(Finding(
                rule=f"permission.tool.{tool.strip().lower()}",
                category="over-permission",
                severity=3,
                file="SKILL.md",
                line=1,
                evidence=f"allowed-tools: {tool}",
                reason=f"ferramenta '{tool}' ({cls}) não justificada pela função declarada",
            ))
    return out
