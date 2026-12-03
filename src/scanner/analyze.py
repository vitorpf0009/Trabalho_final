"""Orquestra o pipeline: ingest -> regras -> permissões -> agregação -> Report."""

from . import permissions, rules
from .aggregate import aggregate
from .ingest import ingest
from .models import Report


def analyze(path: str) -> Report:
    skill = ingest(path)

    findings = []
    for scanner in rules.ALL_SCANNERS:
        findings.extend(scanner(skill))

    requested = permissions.infer_requested(skill, findings)
    justified = permissions.infer_justified(skill)
    over = permissions.over_permission_findings(requested, justified)

    all_findings = findings + over
    verdict, confidence, limitations = aggregate(skill, findings, over)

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
    )
