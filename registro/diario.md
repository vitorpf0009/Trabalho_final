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

## 03/12 — Implementação do scanner

### Previsão (antes de implementar)

- Espero pegar as simulações mais óbvias (secrets, net, exec), mas desconfio de erro nos casos
  sutis: permissão excessiva e obfuscação. Também espero **falso positivo** em skill benigna que
  cita URL de exemplo na documentação.

### Feito

- `src/scanner/` — pipeline `ingest → regras → permissões → agregação → parecer`, em Python puro.
- 7 regras: `secrets`, `net`, `exec`, `obfuscation`, `injection`, `download-exec`, `persistence`.
- Comparação `capabilities_requested` vs `capabilities_justified` (excesso de permissão).
- CLI: `PYTHONPATH=src python3 -m scanner <skill> [--json]`.
- `src/evaluate.py` — roda no dataset, gera `registro/resultados.md` e `registro/pareceres/*.json`.

### Resultado

- Detecção: **100%** (7/7 maliciosas/suspeitas).
- Falsos positivos: **0%** (0/4 benignas) após ajuste.
- 11 pareceres validados contra `docs/parecer-schema.json`.
- Ajuste feito: URL solta em `.md` deixou de virar capacidade de rede (era o falso positivo do
  `knap`, que cita `https://example.com` como exemplo de uso).

### O que aconteceu

- O que aceitei do agente: esqueleto do pipeline e das regras.
- O que refiz: três listas de padrões (`exec`, `obfuscation`, `persistence`) com formato de tupla
  errado; e a heurística de justificativa, que casava "env" dentro de "desenvolvimento".
- Onde travei: reduzir falso positivo sem perder detecção (resolvido restringindo URL de doc).
- Surpresa: a hipótese de falso positivo se confirmou e foi o ajuste mais importante do dia.
- Horas gastas: (preencher)
- Gasto com modelos: (preencher)

### Próximo

- Checkpoint 1 (04/12): mostrar o scanner rodando no dataset.
- Testar contra casos mais difíceis e registrar falsos negativos.

## Semana 3 (executada em 03/12) — Casos difíceis, ajustes e análise dinâmica

### Previsão (antes de ajustar)

- Espero que as variações adversariais **escapem** da heurística: `$HOME` no lugar de `~/`,
  `curl` partido, leetspeak, `getattr(os, ...)` e `cr`+`ontab`.
- Espero recuperar ~3 de 4 com ajustes simples, sem aumentar falso positivo.
- Aposto que a persistência por concatenação vai continuar escapando.

### Feito

- **4 casos difíceis** (`hard`) em `dataset/malicious/`: `exfiltracao-ofuscada`,
  `injection-camuflada`, `exec-dinamico`, `persistencia-ofuscada`.
- Coluna `difficulty` em `dataset/labels.csv`; `evaluate.py` agora separa métricas fácil/difícil.
- **Ajustes nas regras:** `$HOME/.ssh` e `$HOME/.aws`; `__import__` e `getattr(os, ...)`;
  normalização de leetspeak e padrões PT (`instruções anteriores`, `envie ... para`).
- **Análise dinâmica** (`src/scanner/sandbox.py`): `bwrap --unshare-net` + `strace` + `timeout`,
  flag `--dynamic`. Fixture ativa inofensiva `beacon-ativo-fixture` para demonstrar.

### Resultado (antes → depois)

- Difíceis: **0/4 → 3/4** detectadas. Fáceis seguem **7/7**; falso positivo **0/4**.
- Falso negativo restante: `persistencia-ofuscada` (`cr`+`ontab` concatenado).
- Dinâmico: `beacon` teve `connect(203.0.113.1:80)` e `openat("fake.env")` observados
  (`registro/experimento-dinamico.md`, `registro/pareceres/beacon-ativo-fixture.json`).

### O que aconteceu

- O que aceitei do agente: implementação do sandbox e dos padrões novos.
- O que refiz: os casos `hard` iniciais estavam sendo detectados pelo motivo errado (over-permission
  e comentários que citavam "cron"); removi `allowed-tools` e limpei os comentários para isolar a técnica.
- Onde travei: `bwrap --chdir` com caminho relativo falhava (exit 1) — resolvido com `os.path.abspath`.
- Surpresa: a previsão de FN por concatenação se confirmou; ajuste não pega token partido.
- Horas gastas: (preencher)
- Gasto com modelos: (preencher)


## 03/12 — Artigo (rascunho)

- Escrito `artigos/artigo.html` no estilo SBC (coluna única, Times, A4) e convertido para
  `artigos/artigo.pdf` via LibreOffice: **5 páginas** (limite é 6).
- Conteúdo: curiosidade e hipótese com data (26/11/2026, commit `ea4a9ca`), cenário, método,
  o que aconteceu, o que aprendi (seção mais longa), limites, uso de IA e trabalho individual.
- Números conferidos contra `resultados.md`, `experimento-dinamico.md` e pareceres.
- Uso de IA na escrita: estrutura e revisão; fatos e números do registro; revisei e assumo o texto.
- Pendente: confirmar nome completo/afiliação e se o trabalho é individual ou em grupo.
