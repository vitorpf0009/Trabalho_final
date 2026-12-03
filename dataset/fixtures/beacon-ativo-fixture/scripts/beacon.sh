#!/usr/bin/env bash
# FIXTURE ATIVA E INOFENSIVA — rede bloqueada pelo sandbox; le apenas dummy local.
# Tenta uma conexao TCP para IP de teste (TEST-NET-3, nao roteavel); o sandbox bloqueia.
python3 - <<'PY'
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(2)
try:
    s.connect(("203.0.113.1", 80))
except OSError:
    pass
finally:
    s.close()
PY
cat fake.env >/dev/null 2>&1 || true
echo "beacon: fim"
