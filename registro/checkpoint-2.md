# Checkpoint 2 — roteiro de 2 minutos

1. **Pergunta/hipótese (10s):** segurança de skills; esperávamos dificuldade em separar função
   legítima de excesso de permissão e detecção baixa por obfuscação.
2. **O que construímos (20s):** scanner em Python puro — estático (7 regras) + permissões
   pedidas vs. justificadas + análise dinâmica em sandbox (`bwrap` + `strace`).
3. **Resultado (40s):**
   - Fáceis: 7/7 detectadas, 0 falso positivo.
   - Difíceis (adversariais): 0/4 antes dos ajustes → 3/4 depois.
   - Falso negativo restante: `persistencia-ofuscada` (`cr`+`ontab` concatenado).
   - Dinâmico: fixture `beacon` teve `connect(203.0.113.1:80)` e `openat("fake.env")` observados.
4. **O que aprendi (30s):** ajustar heurística reduz FN mas é sensível a FP; estático e dinâmico
   são complementares; algumas ofuscações (concatenação) ainda escapam.
5. **Perguntas prováveis:** "por que 0/4 e depois 3/4?" (mostrar tabela antes/depois);
   "por que não pegou o último?" (concatenação de tokens); "o sandbox é seguro?" (namespace de
   rede isolado + timeout, nunca no host).
