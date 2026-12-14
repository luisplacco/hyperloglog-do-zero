"""Conta linhas distintas na entrada padrão sem guardar o conjunto de linhas."""

import argparse
import sys

from . import HyperLogLog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-p", type=int, default=12, help="precisão de 4 a 18 (padrão 12)")
    parser.add_argument("--metodo", choices=("classico", "ertl"), default="ertl")
    args = parser.parse_args()
    try:
        contador = HyperLogLog(args.p)
    except ValueError as erro:
        parser.error(str(erro))

    for linha in sys.stdin.buffer:
        if linha.endswith(b"\r\n"):
            linha = linha[:-2]
        else:
            linha = linha.removesuffix(b"\n")
        contador.adicionar(linha)
    print(f"{contador.estimar(args.metodo):.0f}")


if __name__ == "__main__":
    main()
