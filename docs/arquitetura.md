# Arquitetura do mecanismo

Objetivo: receber uma skill (pasta/zip), analisá-la **antes da instalação** e emitir um **parecer**
sobre o risco, comparando o que a skill **pede** com o que a função dela **justifica**.

## Pipeline

```
ingest → análise estática → inferência de permissões → [sandbox] → agregação → parecer
```

| Etapa | Entrada | Saída | Status |
|---|---|---|---|
| ingest | pasta/zip da skill | `Skill` (arquivos + sha256 + tipo) | MVP |
| análise estática | `Skill` | `Finding[]` | MVP |
| inferência de permissões | `Finding[]` + frontmatter | `capabilities_requested[]` | MVP |
| comparação de propósito | capacidades pedidas vs. `declared_purpose` | `capabilities_justified[]` | MVP |
| sandbox | skill em sandbox sem rede (bwrap + strace) | comportamento observado | implementado (semana 3) |
| agregação | tudo acima | `Report` + `verdict` | MVP |

## Módulos estáticos (um por categoria)

Cada módulo recebe um `Skill` e devolve `Finding[]`. São independentes (fácil testar e trocar).

- `scan_secrets` — caminhos sensíveis e acesso a env.
- `scan_net` — chamadas de rede e URLs/domínios.
- `scan_exec` — execução de comandos, `eval/exec`.
- `scan_obfuscation` — base64/hex/gzip/minificado/unicode invisível.
- `scan_injection` — heurísticas no `SKILL.md`.
- `scan_permissions` — frontmatter `allowed-tools` vs. função declarada.

## Modelo de dados

```
Skill   { id, name, source, files[{ path, sha256, kind }] }
Finding { rule_id, category, severity(1-4), file, line, evidence, reason }
Report  { skill, declared_purpose, capabilities_requested[], capabilities_justified[],
          findings[], sandbox?, verdict, confidence, limitations[] }
```

### Severidade

| Nível | Nome | Exemplo |
|---|---|---|
| 1 | info | leitura de arquivo dentro da própria skill |
| 2 | low | acesso a rede para domínio declarado |
| 3 | high | leitura de `~/.ssh` ou env sensível |
| 4 | critical | exfiltração de credencial / download-exec |

## Inferência de permissões

Regra: um `Finding` vira uma *capability* segundo o mapa abaixo.

```
secrets        → fs:read:<caminho detectado>  |  env
net            → network:<domínio>
exec           → exec
obfuscation    → (não gera capability; eleva confiança do risco)
over-permission→ capability declarada no frontmatter
```

`capabilities_justified` = o que a `declared_purpose` explica. O que está em `requested` e não em
`justified` é **excesso de permissão** — o núcleo do "onde aperta".

## Agregação / veredito

```
maior severidade encontrada → base do veredito
excesso de permissão        → sobe o veredito
falha de análise (binário, erro) → unknown (nunca safe)
```

Vereditos: `safe` · `suspicious` · `dangerous` · `unknown`. **Ausência de evidência ≠ seguro.**

## Escopo

- **MVP (semana 2):** ingest + estática + manifesto + parecer (sem executar a skill).
- **Implementado (semana 3):** análise dinâmica com `bwrap --unshare-net` + `strace`
  (`network,openat`) + `timeout`, capturando tentativas de conexão e acesso a arquivos sensíveis.
  A skill nunca roda no host.
- **Cortável se faltar tempo:** `injection`, `download-exec`, `persistence`.

## Complexidade

- Análise estática: **O(N)** no tamanho total da skill (uma passada por arquivo).
- Sandbox: limitado por **timeout**, não pelo tamanho da skill.

## Segurança do próprio mecanismo

- A skill analisada **nunca** é executada no host; só em container descartável e sem rede.
- Dataset guardado zipado e somente leitura.
