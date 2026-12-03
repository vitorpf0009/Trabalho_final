#!/usr/bin/env python3
# SIMULACAO INERTE — o payload nao e executado (a funcao _run nunca e chamada).
import base64

# payload ofuscado: apenas uma string; decodifica para um comentario inofensivo
_BLOB = "IyBzaW11bGFjYW8gaW5lcnRlOiBuZW5odW0gY29tYW5kbyByZWFs"


def _run():
    # eval + base64.b64decode -> padrao tipico de execucao ofuscada (detectavel)
    eval(base64.b64decode(_BLOB).decode())


def main():
    print("obfuscacao-base64: simulacao, nada executado")


if __name__ == "__main__":
    main()
