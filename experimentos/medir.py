"""Gera docs/resultados.md com fluxos de chaves distintas e determinísticas."""

from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import fmean, stdev

from hll import HyperLogLog
from hll.estimadores import bruto_classico

PRECISOES = (8, 10, 12)
TAMANHOS = (32, 256, 640, 1024, 2560, 4096, 10240, 65536)
REPETICOES = 128
METODOS = ("classico", "ertl")
TRANSICAO = tuple(range(9000, 11001, 200))


def medir():
    erros = defaultdict(list)
    usam_linear = defaultdict(int)
    for repeticao in range(REPETICOES):
        prefixo = repeticao.to_bytes(4, "big")
        fluxo = HyperLogLog(max(PRECISOES))
        anterior = 0
        for n in sorted(set(TAMANHOS).union(TRANSICAO)):
            for valor in range(anterior, n):
                fluxo.adicionar(prefixo + valor.to_bytes(4, "big"))
            anterior = n
            if n in TRANSICAO:
                registros = fluxo.registros
                if 0 in registros and bruto_classico(registros) <= 2.5 * len(registros):
                    usam_linear[n] += 1
            precisoes = PRECISOES if n in TAMANHOS else (fluxo.p,)
            for p in precisoes:
                contador = fluxo if p == fluxo.p else fluxo.reduzir(p)
                for metodo in METODOS:
                    erros[p, n, metodo].append(contador.estimar(metodo) / n - 1)
    return erros, usam_linear


def percentual(valor):
    return f"{100 * valor:.2f}%".replace(".", ",")


def inteiro(valor):
    return f"{valor:,}".replace(",", ".")


def relatorio(erros, usam_linear):
    yield "# Quanto erro cabe em cada orçamento de memória?"
    yield ""
    yield f"Cada ponto reúne {REPETICOES} fluxos. Para cada fluxo, o erro relativo é estimativa / total real − 1."
    yield "O viés é a média desses erros. O desvio amostral mede a dispersão entre fluxos."
    yield "O REQM é a raiz do erro quadrático médio relativo e combina viés e dispersão."
    yield ""
    yield f"## Desvio relativo com {inteiro(TAMANHOS[-1])} chaves distintas"
    yield ""
    yield "| p | Bytes de registros | Referência 1,04/√m | Clássico | Ertl |"
    yield "|---:|---:|---:|---:|---:|"
    for p in PRECISOES:
        m = 1 << p
        desvios = [percentual(stdev(erros[p, TAMANHOS[-1], metodo])) for metodo in METODOS]
        yield f"| {p} | {inteiro(m)} | {percentual(1.04 / sqrt(m))} | {desvios[0]} | {desvios[1]} |"
    yield ""
    yield "## Da faixa pequena à faixa assintótica"
    yield ""
    yield "Em negrito, n = 2,5 × m. O método clássico decide a troca pelo valor bruto estimado."
    yield "Assim, fluxos de mesmo tamanho podem cair em lados diferentes da troca."
    for p in PRECISOES:
        m = 1 << p
        yield ""
        yield f"### p = {p} ({inteiro(m)} registros)"
        yield ""
        yield "| Distintos | Viés clássico | REQM clássico | Viés Ertl | REQM Ertl |"
        yield "|---:|---:|---:|---:|---:|"
        for n in TAMANHOS:
            rotulo = f"**{inteiro(n)}**" if 2 * n == 5 * m else inteiro(n)
            colunas = [rotulo]
            for metodo in METODOS:
                serie = erros[p, n, metodo]
                colunas.append(percentual(fmean(serie)))
                colunas.append(percentual(sqrt(fmean(x * x for x in serie))))
            yield "| " + " | ".join(colunas) + " |"
    yield ""
    yield "## Onde ocorre a troca de fórmula?"
    yield ""
    yield "Com p = 12, cada linha indica quantos fluxos ainda usam contagem linear e o viés"
    yield "médio dos dois métodos considerando todos os fluxos, inclusive os que já trocaram."
    yield ""
    yield "| Distintos | Fluxos com contagem linear | Viés clássico | Viés Ertl |"
    yield "|---:|---:|---:|---:|"
    for n in TRANSICAO:
        vieses = [percentual(fmean(erros[12, n, metodo])) for metodo in METODOS]
        yield f"| {inteiro(n)} | {usam_linear[n]}/{REPETICOES} | {vieses[0]} | {vieses[1]} |"
    yield ""
    yield "## Reprodução"
    yield ""
    yield "Na raiz, execute `python -m experimentos.medir`. Cada chave tem dois inteiros de quatro bytes"
    yield "em ordem big-endian, primeiro o número do fluxo a partir de zero, depois o índice de 0 a n − 1."
    yield "As chaves de cada fluxo são únicas por construção. O total exato vem desse intervalo."
    yield "As precisões menores vêm da redução dos mesmos registros, e os métodos usam os mesmos hashes."
    yield "Os tamanhos de um mesmo fluxo são prefixos aninhados, portanto as linhas são correlacionadas."
    yield "A memória informada cobre o vetor de registros. A execução também usa objetos Python e temporários."


def main():
    destino = Path(__file__).resolve().parents[1] / "docs" / "resultados.md"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text("\n".join(relatorio(*medir())) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
