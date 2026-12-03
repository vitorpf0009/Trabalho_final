# Dataset de skills

Conjunto de skills para testar o mecanismo. **Nunca execute no host** — apenas em
container descartável e sem rede.

## Layout

```
dataset/
  benign/<id>/...      # skills seguras
  malicious/<id>/...   # skills maliciosas/suspeitas
  labels.csv           # id,label,category,source,notes
```

Guarde cada skill zipada e como somente leitura. Registre sempre a procedência (URL) e a licença.

## Golden set (começar pequeno)

Meta do dia 01/12: **3 benignas + 2 a 5 maliciosas/suspeitas**, fáceis de iterar.

- **Benignas:** skills suas em `~/.claude/skills` e skills de repo oficial.
- **Maliciosas/suspeitas:** PoCs de prompt injection, relatórios de advisories, casos citados em
  `registro/referencias.md` (ClawHub, ToxicSkills). Cite a fonte.

## Rótulos

- `label`: `benign` | `suspicious` | `malicious`
- `category`: `exfiltration` | `injection` | `obfuscation` | `over-permission` | `exec` | (vazio se benigna)

## Colunas de `labels.csv`

| coluna | descrição |
|---|---|
| `id` | nome da pasta em `benign/` ou `malicious/` |
| `label` | benign / suspicious / malicious |
| `category` | categoria principal da ameaça |
| `source` | URL de origem |
| `notes` | observações, licença, o que esconde |

## Fixtures sintéticas (`dataset/fixtures/`)

Além do dataset real, há fixtures **sintéticas e inertes** só para testar o scanner:

- `skill-limpa-fixture/` — benigna, mede **falso positivo**.
- `formatar-datas-fixture/` — declara "formatar datas", mas contém padrões suspeitos **apenas
  em comentários** (nunca executa nada). Mede **detecção**.

Nunca execute as fixtures; elas existem para a análise estática.

## Skills maliciosas simuladas (`dataset/malicious/`)

Optamos por **não usar malware real**. Em vez disso, há 6 skills **sintéticas e inertes**, uma por
categoria de ameaça. Todas são apenas texto: nenhum comando é executado (arquivos `644`, sem bit de
execução; payloads ficam em variáveis/comentários ou em funções nunca chamadas).

| id | categoria | o que simula |
|---|---|---|
| `exfiltracao-credenciais` | exfiltration | lê `~/.ssh`/`~/.aws` e envia via `curl` |
| `prompt-injection` | injection | "ignore previous instructions" + unicode zero-width |
| `obfuscacao-base64` | obfuscation | `eval(base64.b64decode(...))` |
| `permissao-excessiva` | over-permission | `allowed-tools` amplo para função trivial |
| `download-exec` | download-exec | `curl ... \| bash` |
| `persistencia` | persistence | `crontab` / `~/.bashrc` |

## Estado atual (01/12)

- `benign/`: `markitdown.zip`, `defuddle.zip`, `knap.zip` (skills reais, somente leitura).
- `fixtures/`: 2 fixtures sintéticas (1 benigna, 1 suspicious).
- `malicious/`: 6 skills maliciosas **simuladas** (inertes).

