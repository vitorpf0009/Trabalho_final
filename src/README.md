# Scanner de skills

Analisa uma skill **antes da instalação** e emite um parecer de risco conforme
`docs/parecer-schema.json`. Python puro (stdlib), sem dependências.

## Uso

```bash
# parecer legível
PYTHONPATH=src python3 -m scanner dataset/malicious/exfiltracao-credenciais

# parecer JSON (schema)
PYTHONPATH=src python3 -m scanner dataset/benign/knap.zip --json

# rodar no dataset inteiro e gerar registro/resultados.md + registro/pareceres/
PYTHONPATH=src python3 src/evaluate.py
```

## Pipeline

```
ingest → regras estáticas → permissões (pedidas vs. justificadas) → agregação → parecer
```

- `ingest.py` — abre pasta/zip, hash SHA-256, separa texto/binário, lê o frontmatter.
- `rules.py` — `secrets`, `net`, `exec`, `obfuscation`, `injection`, `download-exec`, `persistence`.
- `permissions.py` — converte findings em capacidades pedidas e compara com a função declarada.
- `aggregate.py` — veredito (`safe`/`suspicious`/`dangerous`/`unknown`) + confiança + limitações.
- `report.py` — serializa no schema e em texto.

## Escopo e limites

- Só análise **estática**: a skill nunca é executada.
- Complexidade **O(N)** no tamanho total da skill.
- Sandbox de execução é trabalho futuro (semana 3, stretch).
