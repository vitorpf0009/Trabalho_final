"""Serialização do parecer (JSON conforme docs/parecer-schema.json) e texto legível."""

import json


def finding_to_dict(f):
    return {
        "rule": f.rule,
        "category": f.category,
        "severity": f.severity,
        "file": f.file,
        "line": f.line,
        "evidence": f.evidence,
        "reason": f.reason,
    }


def to_dict(report):
    out = {
        "skill": report.skill,
        "source": report.source,
        "declared_purpose": report.declared_purpose,
        "capabilities_requested": report.capabilities_requested,
        "capabilities_justified": report.capabilities_justified,
        "findings": [finding_to_dict(f) for f in report.findings],
        "verdict": report.verdict,
        "confidence": report.confidence,
        "limitations": report.limitations,
    }
    if report.sandbox is not None:
        sb = report.sandbox
        out["sandbox"] = {
            "executed": bool(sb.get("executed")),
            "network_attempts": list(sb.get("network_attempts") or []),
            "files_touched": list(sb.get("files_touched") or []),
        }
    return out


def to_json(report):
    return json.dumps(to_dict(report), ensure_ascii=False, indent=2)


def to_text(report):
    lines = []
    lines.append(f"Skill: {report.skill}")
    lines.append(f"Origem: {report.source}")
    lines.append(f"Função declarada: {report.declared_purpose or '(sem descrição)'}")
    lines.append(f"Veredito: {report.verdict.upper()}  (confiança {report.confidence})")
    lines.append("")
    lines.append("Permissões pedidas:")
    for c in report.capabilities_requested or ["(nenhuma)"]:
        lines.append(f"  - {c}")
    lines.append("Permissões justificadas:")
    for c in report.capabilities_justified or ["(nenhuma)"]:
        lines.append(f"  - {c}")
    lines.append("")
    lines.append(f"Findings ({len(report.findings)}):")
    for f in report.findings:
        lines.append(f"  [{f.severity}] {f.category}/{f.rule} — {f.file}:{f.line}")
        lines.append(f"        {f.evidence}")
        lines.append(f"        -> {f.reason}")
    if not report.findings:
        lines.append("  (nenhum)")
    lines.append("")
    lines.append("Limitações:")
    for lim in report.limitations:
        lines.append(f"  - {lim}")
    return "\n".join(lines)
