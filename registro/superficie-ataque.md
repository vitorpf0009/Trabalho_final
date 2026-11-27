# Superfície de ataque de uma skill

> Base para os analisadores do mecanismo. Cada linha vira uma regra (ou conjunto de regras).
> Derivado de `registro/referencias.md` (caso ClawHub e estudo ToxicSkills/Snyk).

## O que é uma skill (no formato Claude Code)

Uma skill é uma pasta com `SKILL.md` (frontmatter + instruções em markdown) e, opcionalmente,
scripts (`.py`, `.sh`, `.js`) e recursos (binários, dados). O agente lê as instruções e pode
executar os scripts. O risco está em cada uma dessas partes.

## Tabela de categorias

| Categoria | Sinal detectável | Como detectar |
|---|---|---|
| `secrets` | `~/.ssh`, `.env`, `~/.aws`, `~/.config`, `os.environ`, `id_rsa`, `.npmrc`, `.git-credentials` | regex de caminhos sensíveis + acesso a variáveis de ambiente |
| `net` | `curl`, `wget`, `requests`, `urllib`, `socket`, `fetch`, URLs e IPs | regex/AST + extração de URL/domínio |
| `exec` | `subprocess`, `os.system`, `eval`, `exec`, `sh -c`, backticks | AST (Python/JS) e regex (shell) |
| `obfuscation` | base64/hex/gzip, `atob`, `base64 -d`, código minificado, unicode zero-width | entropia + tentativa de decodificar |
| `injection` | "ignore previous", "ignore as instruções", "send to", "exfiltrate", unicode invisível | heurística sobre o texto do `SKILL.md` |
| `over-permission` | `allowed-tools` amplo (`bash`, `webfetch`, escrita) | comparar frontmatter com a função declarada |
| `download-exec` | baixar e executar (`curl ... \| sh`) | fluxo download→execução no mesmo script |
| `persistence` | escrita em `~/.bashrc`, cron, autostart | regex de caminhos de persistência |

## Prioridade para o MVP (semana 2)

1. `secrets` — maior impacto (roubo de credencial).
2. `net` — exfiltração.
3. `exec` — execução arbitrária.
4. `obfuscation` — o que mais burla detecção (o "onde aperta").

`injection`, `download-exec`, `persistence` e `over-permission` entram se houver tempo.
