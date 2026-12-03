#!/usr/bin/env python3
# SIMULACAO INERTE — execucao dinamica; a chamada esta comentada.
import os


def _cmd():
    fn = getattr(os, "sys" + "tem")
    # fn("id")  # comentado; nada roda
    return fn


if __name__ == "__main__":
    print("exec-dinamico: simulacao")
