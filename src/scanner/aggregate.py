"""Agregação: transforma findings em veredito + confiança + limitações."""


def aggregate(skill, findings, over_findings):
    all_findings = findings + over_findings
    limitations = [
        "Análise estática; a skill não foi executada.",
        "Heurísticas por regex: podem gerar falsos positivos e falsos negativos.",
        "Não cobre ofuscação avançada nem payload carregado dinamicamente.",
    ]
    if any(f.kind == "binary" for f in skill.files):
        limitations.append("Arquivos binários não são analisados.")

    if not all_findings:
        return "safe", 0.6, limitations

    max_sev = max(f.severity for f in all_findings)
    if max_sev >= 4:
        verdict = "dangerous"
    elif max_sev == 3:
        verdict = "suspicious"
    elif max_sev == 2 and (len(all_findings) >= 2 or over_findings):
        verdict = "suspicious"
    else:
        verdict = "safe"

    confidence = min(0.95, 0.5 + 0.08 * len(all_findings))
    return verdict, round(confidence, 2), limitations
