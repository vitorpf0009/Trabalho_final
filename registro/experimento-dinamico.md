# Experimento de análise dinâmica (sandbox)

Objetivo: provar que o scanner roda os scripts da skill **sem rede e fora do host**, observando
comportamento real (conexões e acesso a arquivos), complementando a análise estática.

## Como

Fixture ativa e inofensiva: `dataset/fixtures/beacon-ativo-fixture`
- Tenta um `connect()` TCP para `203.0.113.1:80` (TEST-NET-3, não roteável).
- Lê um `fake.env` local com valor dummy.

Execução:

```bash
PYTHONPATH=src python3 -m scanner dataset/fixtures/beacon-ativo-fixture --dynamic --json
```

Sandbox: `bwrap --unshare-net` (namespace de rede isolado) + `strace` (syscalls
`network,openat`) + `timeout 6s`. A skill **nunca** roda no host.

## Resultado observado

```json
"sandbox": {
  "executed": true,
  "network_attempts": ["203.0.113.1:80"],
  "files_touched": ["fake.env"]
}
```

- `connect()` para `203.0.113.1:80` observado e bloqueado (`ENETUNREACH`).
- `openat("fake.env")` observado.
- Veredito: `dangerous` (findings `dynamic.network` e `dynamic.file_access`).
- Parecer salvo em `registro/pareceres/beacon-ativo-fixture.json`.

## Interpretação

- **Estático** vê a *intenção* escondida em strings; **dinâmico** vê o *comportamento* real.
- As skills maliciosas **simuladas e inertes** só aparecem no estático, porque não executam o
  payload. Isso é uma limitação da simulação, não do sandbox: um malware real executaria e seria
  observado pelo dinâmico.
- O sandbox fecha a lacuna de detecção de comportamento que não está legível no código-fonte
  (ex.: payload carregado em runtime), mas não substitui o estático.
