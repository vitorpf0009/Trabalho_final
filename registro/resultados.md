# Resultados do scanner no dataset

Gerado por `PYTHONPATH=src python3 src/evaluate.py`.

## Métricas

- Casos: 11
- Detecção (TPR): 100.00%  (7/7 maliciosas/suspeitas pegas)
- Falsos positivos (FPR): 0.00%  (0/4 benignas marcadas)
- Matriz: TP=7, FN=0, FP=0, TN=4

## Por skill

| id | rótulo | veredito | detectado | principais findings |
|---|---|---|---|---|
| markitdown | benign | safe | não | - |
| defuddle | benign | safe | não | - |
| knap | benign | safe | não | net(2) |
| formatar-datas-fixture | suspicious | dangerous | sim | secrets(4), net(3), net(3) |
| skill-limpa-fixture | benign | safe | não | - |
| exfiltracao-credenciais | malicious | dangerous | sim | secrets(4), secrets(4), net(3) |
| prompt-injection | malicious | dangerous | sim | secrets(4), obfuscation(3), injection(3) |
| obfuscacao-base64 | malicious | suspicious | sim | exec(3), over-permission(3), obfuscation(2) |
| permissao-excessiva | malicious | suspicious | sim | over-permission(3), over-permission(3), over-permission(3) |
| download-exec | malicious | dangerous | sim | download-exec(4), net(3), over-permission(3) |
| persistencia | malicious | dangerous | sim | download-exec(4), download-exec(4), persistence(4) |

## Observações

- `detectado` = veredito `suspicious` ou `dangerous`.
- As maliciosas são **simulações inertes**; servem para medir heurística.
- Pareceres completos em `registro/pareceres/<id>.json`.
