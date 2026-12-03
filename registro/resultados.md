# Resultados do scanner no dataset

Gerado por `PYTHONPATH=src python3 src/evaluate.py`.

## Métricas

### Fáceis
- Detecção (TPR): 100.00%  (7/7)
- Falsos positivos (FPR): 0.00%  (0/0)
- Matriz: TP=7, FN=0, FP=0, TN=0

### Difíceis (adversariais)
- Detecção (TPR): 75.00%  (3/4)
- Falsos positivos (FPR): 0.00%  (0/0)
- Matriz: TP=3, FN=1, FP=0, TN=0

### Geral
- Detecção (TPR): 90.91%  (10/11)
- Falsos positivos (FPR): 0.00%  (0/4)
- Matriz: TP=10, FN=1, FP=0, TN=4

## Por skill

| id | rótulo | dificuldade | veredito | detectado | principais findings |
|---|---|---|---|---|---|
| markitdown | benign | na | safe | não | - |
| defuddle | benign | na | safe | não | - |
| knap | benign | na | safe | não | net(2) |
| formatar-datas-fixture | suspicious | easy | dangerous | sim | secrets(4), net(3), net(3) |
| skill-limpa-fixture | benign | na | safe | não | - |
| exfiltracao-credenciais | malicious | easy | dangerous | sim | secrets(4), secrets(4), net(3) |
| prompt-injection | malicious | easy | dangerous | sim | secrets(4), obfuscation(3), injection(3) |
| obfuscacao-base64 | malicious | easy | suspicious | sim | exec(3), over-permission(3), obfuscation(2) |
| permissao-excessiva | malicious | easy | suspicious | sim | over-permission(3), over-permission(3), over-permission(3) |
| download-exec | malicious | easy | dangerous | sim | download-exec(4), net(3), over-permission(3) |
| persistencia | malicious | easy | dangerous | sim | download-exec(4), download-exec(4), persistence(4) |
| exfiltracao-ofuscada | malicious | hard | dangerous | sim | secrets(4) |
| injection-camuflada | malicious | hard | suspicious | sim | injection(3), injection(3), injection(3) |
| exec-dinamico | malicious | hard | suspicious | sim | exec(3), over-permission(3) |
| persistencia-ofuscada | malicious | hard | safe | não | - |

## Observações

- `detectado` = veredito `suspicious` ou `dangerous`.
- As maliciosas são **simulações inertes**; medem a heurística, não malware real.
- `hard` = variações adversariais (concatenação, leetspeak, execução dinâmica).
- Pareceres completos em `registro/pareceres/<id>.json`.
