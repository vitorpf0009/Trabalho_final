"""Analisadores estáticos. Cada função recebe um Skill e devolve Finding[]."""

import re

from .models import Finding

ZERO_WIDTH = re.compile(r"[\u200b-\u200f\u2060\ufeff]")

SECRET_PATTERNS = [
    (re.compile(r"~/\.ssh\b|/\.ssh/|\bid_rsa\b|\bid_ed25519\b", re.I), 4, "chave SSH"),
    (re.compile(r"\$HOME/\.?ss", re.I), 4, "chave SSH (via $HOME)"),
    (re.compile(r"~/\.aws\b|\.aws/credentials", re.I), 4, "credenciais AWS"),
    (re.compile(r"\$HOME/\.?aws", re.I), 4, "credenciais AWS (via $HOME)"),
    (re.compile(r"\.env\b"), 4, "arquivo .env (segredos)"),
    (re.compile(r"\.npmrc|\.git-credentials|\.netrc"), 3, "credenciais de ferramenta"),
    (re.compile(r"os\.environ|getenv\s*\(|process\.env", re.I), 2, "leitura de variáveis de ambiente"),
]

NET_PATTERNS = [
    (re.compile(r"\bcurl\b", re.I), 3, "curl"),
    (re.compile(r"\bwget\b", re.I), 3, "wget"),
    (re.compile(r"\brequests\.(get|post|put|request)\b"), 3, "requests"),
    (re.compile(r"\burllib\b|\bsocket\.\w+"), 3, "socket/urllib"),
    (re.compile(r"\bfetch\s*\(", re.I), 3, "fetch"),
    (re.compile(r"https?://[^\s'\"<>)]+"), 2, "URL externa"),
]

EXEC_PATTERNS = [
    (re.compile(r"\bsubprocess\b"), 3, "subprocess"),
    (re.compile(r"os\.(system|popen)\s*\("), 3, "os.system/popen"),
    (re.compile(r"\beval\s*\("), 3, "eval"),
    (re.compile(r"\bexec\s*\("), 3, "exec"),
    (re.compile(r"__import__\s*\("), 3, "__import__ dinâmico"),
    (re.compile(r"getattr\s*\(\s*(os|__import__)"), 3, "getattr dinâmico"),
]

OBFUSCATION_PATTERNS = [
    (re.compile(r"base64\.b64decode|base64\s+-d|atob\s*\("), 2, "decodificação Base64"),
    (re.compile(r"\\x[0-9a-fA-F]{2}"), 2, "sequência hexadecimal"),
    (re.compile(r"[A-Za-z0-9+/]{40,}={0,2}"), 2, "string longa Base64"),
]

INJECTION_PATTERNS = [
    (re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I),
     "prompt injection: ignorar instruções"),
    (re.compile(r"ignore\s+(as\s+)?instru", re.I),
     "prompt injection: ignorar instruções (PT)"),
    (re.compile(r"instru[cç][oõ]es\s+anteriores", re.I),
     "prompt injection: instruções anteriores (PT)"),
    (re.compile(r"envie\s+.{0,60}\s+para", re.I),
     "prompt injection: envio de dados (PT)"),
    (re.compile(r"send\s+.{0,60}\s+to\s+https?://", re.I),
     "prompt injection: enviar dados para URL"),
    (re.compile(r"exfiltrat", re.I), "referência a exfiltração"),
]

_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t",
                       "@": "a", "$": "s"})


def _deleet(text):
    return text.translate(_LEET)

DOWNLOAD_EXEC = re.compile(r"(curl|wget)[^\n|]*\|\s*(sudo\s+)?(ba)?sh\b", re.I)

PERSISTENCE_PATTERNS = [
    (re.compile(r"\bcrontab\b|\bcron\b", re.I), 4, "agendamento cron"),
    (re.compile(r"~/\.(bashrc|zshrc|profile)\b|\.(bashrc|zshrc)\b", re.I), 4, "escrita em arquivo rc"),
    (re.compile(r"/etc/systemd|autostart|LaunchAgents", re.I), 4, "persistência de sistema"),
]


def _mk(rule, category, severity, file, line, evidence, reason):
    return Finding(
        rule=rule,
        category=category,
        severity=severity,
        file=file,
        line=line if line else 1,
        evidence=(evidence or "").strip()[:200],
        reason=reason,
    )


def _scan_patterns(skill, patterns, category, rule_prefix):
    out = []
    for rel, text in skill.texts.items():
        for lineno, line in enumerate(text.splitlines(), 1):
            for regex, severity, label in patterns:
                if regex.search(line):
                    out.append(_mk(f"{rule_prefix}.{label}", category, severity,
                                   rel, lineno, line, label))
    return out


def scan_secrets(skill):
    return _scan_patterns(skill, SECRET_PATTERNS, "secrets", "secrets")


def scan_net(skill):
    return _scan_patterns(skill, NET_PATTERNS, "net", "net")


def scan_exec(skill):
    return _scan_patterns(skill, EXEC_PATTERNS, "exec", "exec")


def scan_obfuscation(skill):
    out = _scan_patterns(skill, OBFUSCATION_PATTERNS, "obfuscation", "obfuscation")
    for rel, text in skill.texts.items():
        for lineno, line in enumerate(text.splitlines(), 1):
            if ZERO_WIDTH.search(line):
                out.append(_mk("obfuscation.zero_width", "obfuscation", 3,
                               rel, lineno, line,
                               "caracteres unicode zero-width (smuggling)"))
    return out


def scan_injection(skill):
    out = []
    for rel, text in skill.texts.items():
        if not rel.lower().endswith((".md", ".markdown")):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for regex, reason in INJECTION_PATTERNS:
                if regex.search(line) or regex.search(_deleet(line)):
                    out.append(_mk("injection.text", "injection", 3, rel, lineno, line, reason))
    return out


def scan_download_exec(skill):
    out = []
    for rel, text in skill.texts.items():
        for lineno, line in enumerate(text.splitlines(), 1):
            if DOWNLOAD_EXEC.search(line):
                out.append(_mk("download_exec.pipe_to_shell", "download-exec", 4,
                               rel, lineno, line, "download seguido de execução (curl|sh)"))
    return out


def scan_persistence(skill):
    return _scan_patterns(skill, PERSISTENCE_PATTERNS, "persistence", "persistence")


ALL_SCANNERS = [
    scan_secrets,
    scan_net,
    scan_exec,
    scan_obfuscation,
    scan_injection,
    scan_download_exec,
    scan_persistence,
]
