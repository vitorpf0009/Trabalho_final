"""Roda o scanner sobre o dataset e gera registro/resultados.md e os pareceres.

Uso (a partir da raiz do repo):
    PYTHONPATH=src python3 src/evaluate.py
"""

import csv
import json
import os

from scanner.analyze import analyze
from scanner.report import to_dict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET = os.path.join(BASE, "dataset")
REGISTRO = os.path.join(BASE, "registro")
PARECERES = os.path.join(REGISTRO, "pareceres")

DETECTED = {"suspicious", "dangerous"}


def resolve(skill_id):
    candidates = [
        os.path.join(DATASET, "malicious", skill_id),
        os.path.join(DATASET, "benign", skill_id + ".zip"),
        os.path.join(DATASET, "benign", skill_id),
        os.path.join(DATASET, "fixtures", skill_id),
        skill_id,
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def main():
    os.makedirs(PARECERES, exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(DATASET, "labels.csv"), encoding="utf-8")))

    results = []
    tp = fp = fn = tn = 0
    for row in rows:
        sid = row["id"]
        label = row["label"]
        path = resolve(sid)
        if path is None:
            results.append((sid, label, "N/A", "caminho não encontrado", []))
            continue
        report = analyze(path)
        detected = report.verdict in DETECTED
        expected = label in ("malicious", "suspicious")
        if expected and detected:
            tp += 1
        elif expected and not detected:
            fn += 1
        elif not expected and detected:
            fp += 1
        else:
            tn += 1

        with open(os.path.join(PARECERES, sid + ".json"), "w", encoding="utf-8") as fh:
            json.dump(to_dict(report), fh, ensure_ascii=False, indent=2)

        top = sorted(report.findings, key=lambda f: -f.severity)[:3]
        resumo = ", ".join(f"{f.category}({f.severity})" for f in top) or "-"
        results.append((sid, label, report.verdict, "sim" if detected else "não", resumo))

    total_pos = tp + fn
    total_neg = fp + tn
    tpr = tp / total_pos if total_pos else 0.0
    fpr = fp / total_neg if total_neg else 0.0

    lines = []
    lines.append("# Resultados do scanner no dataset")
    lines.append("")
    lines.append("Gerado por `PYTHONPATH=src python3 src/evaluate.py`.")
    lines.append("")
    lines.append("## Métricas")
    lines.append("")
    lines.append(f"- Casos: {len(rows)}")
    lines.append(f"- Detecção (TPR): {tpr:.2%}  ({tp}/{total_pos} maliciosas/suspeitas pegas)")
    lines.append(f"- Falsos positivos (FPR): {fpr:.2%}  ({fp}/{total_neg} benignas marcadas)")
    lines.append(f"- Matriz: TP={tp}, FN={fn}, FP={fp}, TN={tn}")
    lines.append("")
    lines.append("## Por skill")
    lines.append("")
    lines.append("| id | rótulo | veredito | detectado | principais findings |")
    lines.append("|---|---|---|---|---|")
    for sid, label, verdict, det, resumo in results:
        lines.append(f"| {sid} | {label} | {verdict} | {det} | {resumo} |")
    lines.append("")
    lines.append("## Observações")
    lines.append("")
    lines.append("- `detectado` = veredito `suspicious` ou `dangerous`.")
    lines.append("- As maliciosas são **simulações inertes**; servem para medir heurística.")
    lines.append("- Pareceres completos em `registro/pareceres/<id>.json`.")
    lines.append("")

    out = os.path.join(REGISTRO, "resultados.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print("\n".join(lines))


if __name__ == "__main__":
    main()
