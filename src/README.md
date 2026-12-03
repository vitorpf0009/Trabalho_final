# Scanner de skills

Analisa uma skill **antes da instalação** e emite um parecer de risco conforme
`docs/parecer-schema.json`. Python puro (stdlib), sem dependências.

## Uso

```bash
# parecer legível
PYTHONPATH=src python3 -m scanner dataset/malicious/exfiltracao-credenciais

# parecer JSON (schema)
PYTHONPATH=src python3 -m scanner dataset/benign/knap.zip --json

# análise dinâmica: roda scripts em sandbox sem rede (bwrap + strace) e observa comportamento
PYTHONPATH=src python3 -m scanner dataset/fixtures/beacon-ativo-fixture --dynamic --json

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
- `sandbox.py` — análise dinâmica opcional (`--dynamic`): executa scripts com `bwrap --unshare-net`
  + `strace` + `timeout`, registrando conexões e arquivos sensíveis acessados.
- `aggregate.py` — veredito (`safe`/`suspicious`/`dangerous`/`unknown`) + confiança + limitações.
- `report.py` — serializa no schema e em texto.

## Escopo e limites

- Análise **estática** por padrão; a skill não é executada.
- Análise **dinâmica** opcional (`--dynamic`) em sandbox **sem rede**; nunca no host.
- Complexidade estática **O(N)** no tamanho total da skill; dinâmica limitada por `timeout`.
- Não cobre ofuscação avançada nem payload carregado dinamicamente em runtime.
