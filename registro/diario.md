# Diário do projeto

Registro contínuo. Cada previsão é anotada **antes** da etapa a que se refere.

## 30/11 — Base e modelo de ameaça

- Estruturei o repo e revisei as referências (ClawHub, ToxicSkills/Snyk) em `registro/referencias.md`.
- Defini o modelo de ameaça: roubo de informação, comunicação com servidor externo, downloads
  maliciosos, execução de comandos (inclusive Base64) e atualizações maliciosas.
- Saída do dia: `registro/referencias.md` com casos reais e o modelo de ameaça.

## 01/12 — Projeto do mecanismo

### Previsão (antes de começar)

- Tempo estimado: ~4h.
- Vou delegar ao agente: rascunho do schema JSON e a lista inicial de sinais por categoria.
- Eu decido: o modelo de permissões, o escopo MVP e a priorização das regras.
- Onde acho que vou travar: separar "capacidade pedida" de "capacidade justificada".

### Feito

- `registro/superficie-ataque.md` — tabela categoria → sinal → detecção.
- `docs/arquitetura.md` — pipeline, módulos, modelo de dados, escopo, complexidade.
- `docs/parecer-schema.json` — schema do parecer (validado como JSON).
- `registro/exemplo-parecer.md` — parecer preenchido de exemplo.
- `dataset/` — 3 skills benignas reais zipadas (markitdown, defuddle, knap) + 2 fixtures
  sintéticas inertes + `labels.csv` preenchido + README.
- `dataset/malicious/` — 6 skills maliciosas **simuladas e inertes** (uma por categoria), em vez de
  malware real: exfiltracao-credenciais, prompt-injection, obfuscacao-base64, permissao-excessiva,
  download-exec e persistencia.

### Decisões

- Pipeline MVP: ingest → análise estática → inferência de permissões → agregação → parecer.
  O sandbox de execução fica para a semana 3 (stretch).
- Prioridade das regras: secrets > net > exec > obfuscation. `injection`, `download-exec`,
  `persistence` e `over-permission` são cortáveis.
- Veredito: `unknown` nunca equivale a `safe`; `limitations` sempre preenchido.
- Dataset: 3 benignas reais + 2 fixtures + 6 skills maliciosas **simuladas e inertes** (uma por
  categoria). Decisão de não usar malware real por segurança e por não expor o ambiente.

### O que aconteceu

- O que aceitei do agente: rascunho do schema JSON, tabela de sinais por categoria, texto-base da
  arquitetura e empacotamento das skills benignas.
- O que refiz: nada foi reescrito do zero; revisei e mantive o rascunho (schema e arquitetura).
- O que não deleguei: priorização das regras, escopo MVP e escolha do golden set.
- Onde travei / segue em aberto: separar "capacidade pedida" de "capacidade justificada" — só dá
  pra validar na implementação (semana 2, dias seguintes).
- Surpresa: fixtures sintéticas inertes permitem testar o scanner (detecção e falso positivo) sem
  executar nada nem depender de malware real.
- Horas gastas: (preencher)
- Gasto com modelos: (preencher)

### Próximo

- Implementar o scanner estático (qua 02/12) e medir detecção contra as 6 simulações.
- Preencher horas/gasto acima e commitar o dataset.
