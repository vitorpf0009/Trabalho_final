# Diário do projeto

Registro contínuo. Cada previsão é anotada **antes** da etapa a que se refere.

## 30/11 — Base e modelo de ameaça

- Feito: estrutura do repo, referências (ClawHub, ToxicSkills/Snyk) em `registro/referencias.md`,
  modelo de ameaça.

## 01/12 — Projeto do mecanismo

### Previsão (antes de começar)

- Tempo estimado: ~4h.
- Vou delegar ao agente: rascunho do schema JSON e a lista inicial de sinais por categoria.
- Eu decido: o modelo de permissões, o escopo MVP e a priorização das regras.
- Onde acho que vou travar: separar "capacidade pedida" de "capacidade justificada".

### Feito

- `registro/superficie-ataque.md` — tabela categoria → sinal → detecção.
- `docs/arquitetura.md` — pipeline, módulos, modelo de dados, escopo, complexidade.
- `docs/parecer-schema.json` — schema do parecer.
- `registro/exemplo-parecer.md` — parecer preenchido de exemplo.
- `dataset/` — estrutura + `labels.csv` + README (golden set a preencher).

