"""Orquestra o pipeline: ingest -> regras -> permissões -> [sandbox] -> agregação -> Report."""

from . import permissions, rules
from .aggregate import aggregate
from .ingest import ingest
from .models import Finding, Report
from .sandbox import run_skill


def _dynamic_findings(sandbox):
    out = []
    nets = sandbox.get("network_attempts") or []
    files = sandbox.get("files_touched") or []
    if nets:
        out.append(Finding(
            rule="dynamic.network", category="net", severity=3,
            file="<sandbox>", line=1, evidence=", ".join(nets),
            reason="tentativa de conexão de rede observada em execução",
        ))
    if files:
        out.append(Finding(
            rule="dynamic.file_access", category="secrets", severity=4,
            file="<sandbox>", line=1, evidence=", ".join(files),
            reason="acesso a arquivo sensível observado em execução",
        ))
    return out


def analyze(path: str, dynamic: bool = False) -> Report:
    skill = ingest(path)

    findings = []
    for scanner in rules.ALL_SCANNERS:
        findings.extend(scanner(skill))

    sandbox = None
    if dynamic:
        sandbox = run_skill(path)
        findings.extend(_dynamic_findings(sandbox))

    requested = permissions.infer_requested(skill, findings)
    justified = permissions.infer_justified(skill)
    over = permissions.over_permission_findings(requested, justified)

    all_findings = findings + over
    verdict, confidence, limitations = aggregate(skill, findings, over)
    if dynamic and sandbox is not None and not sandbox.get("executed"):
        limitations.append("Nenhum script executável encontrado para análise dinâmica.")

    return Report(
        skill=skill.name or skill.id,
        source=skill.source,
        declared_purpose=skill.declared_purpose,
        capabilities_requested=requested,
        capabilities_justified=justified,
        findings=all_findings,
        verdict=verdict,
        confidence=confidence,
        limitations=limitations,
        sandbox=sandbox,
    )
