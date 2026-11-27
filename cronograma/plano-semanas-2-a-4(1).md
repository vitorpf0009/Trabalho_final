# Plano do projeto — Semanas 2 a 4

## Semana 2 — 30/11 a 04/12 (construção \+ checkpoint 1\)

### Seg 30/11 — Base e modelo de ameaça

- Estruturar o repo (`proposta/`, `registro/`, `src/`, `artigos/`).  
- Levantar casos reais de skills maliciosas reportadas (fonte, o que escondiam, como burlavam). Salvar em `registro/referencias.md`.  
- Definir o modelo de ameaça: o que uma skill pode fazer de perigoso (ler arquivos, rede, exec shell, escrever disco).  
- Antes de começar: anotar previsão (tempo, o que delegar, onde acha que vai travar) \+ teto de gasto.

### Ter 01/12 — Projeto do mecanismo

- Desenhar a arquitetura: análise estática (o que a skill lê/chama) \+ manifesto de permissões \+ (se der) execução em sandbox.  
- Definir o formato do parecer (ex.: risco, permissões pedidas, trechos suspeitos, veredito).  
- Montar um dataset de skills (seguras \+ maliciosas) para testar depois.

### Qua 02/12 — Implementação (estática)

- Com o agente: implementar o scanner estático (rede, shell, acesso a arquivos, obfuscação).  
- Registrar: o que delegou, o que aceitou, o que refez.

### Qui 03/12 — Modelo de permissões

- Implementar o comparativo "o que a skill pede" vs. "o que a função dela justifica" (seu ponto de maior dificuldade).

### Sex 04/12 — Checkpoint 1 (2 min em aula)

- Mostrar o que já existe e o que aprendeu até aqui.  
- Commit do diário; registrar horas e gasto. 

---

## Semana 3 — 07/12 a 11/12 (análise dinâmica \+ checkpoint 2\)

### Seg 07/12 — Análise dinâmica

- Rodar skills em ambiente descartável (container/VM) e observar comportamento real.

### Ter 08/12 — Parecer final

- Unir estática \+ dinâmica no parecer final.

### Qua 09/12 — Testar contra o dataset

- Medir detecção. Detecção baixa já era esperada (você previu): registre como resultado, não como fracasso.

### Qui 10/12 — Ajustes

- Reduzir falsos positivos/negativos; documentar limites do que o mecanismo não pega.

### Sex 11/12 — Checkpoint 2 (2 min em aula)

- Checkpoint 2 \+ commit do diário.

---

## Semana 4 — 14/12 a 18/12 (fechamento \+ apresentação)

- 