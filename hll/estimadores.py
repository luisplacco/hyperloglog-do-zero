"""Estimadores de Flajolet et al. (2007) e Ertl (Algoritmo 6)."""

from math import fsum, inf, log, sqrt


def bruto_classico(registros: bytearray) -> float:
    """Estimativa harmônica antes da correção para a faixa pequena."""
    m = len(registros)
    alfa = {16: 0.673, 32: 0.697, 64: 0.709}.get(m, 0.7213 / (1 + 1.079 / m))
    return alfa * m * m / fsum(2.0 ** -posto for posto in registros)


def classico(registros: bytearray) -> float:
    """HLL de 64 bits com contagem linear na faixa pequena."""
    m = len(registros)
    bruto = bruto_classico(registros)
    vazios = registros.count(0)
    if bruto <= 2.5 * m and vazios:
        return m * log(m / vazios)
    return bruto


def _sigma(x: float) -> float:
    """Correção da contribuição dos registros vazios, para 0 <= x < 1."""
    soma = x
    peso = 1.0
    while True:
        x *= x
        nova = soma + peso * x
        if nova == soma:
            return soma
        soma = nova
        peso *= 2


def _tau(x: float) -> float:
    """Correção de saturação, para 0 < x <= 1."""
    soma = 1 - x
    peso = 1.0
    while True:
        x = sqrt(x)
        peso /= 2
        nova = soma - peso * (1 - x) ** 2
        if nova == soma:
            return soma / 3
        soma = nova


def ertl(registros: bytearray, q: int) -> float:
    """Estimativa pelo histograma dos postos, incluindo os dois extremos."""
    m = len(registros)
    histograma = [0] * (q + 2)
    for posto in registros:
        histograma[posto] += 1
    if histograma[0] == m:
        return 0.0
    if histograma[q + 1] == m:
        return inf

    vazios = histograma[0] / m
    saturados = histograma[q + 1] / m
    interior = fsum(histograma[r] * 2.0 ** -r for r in range(1, q + 1))
    denominador = m * _sigma(vazios) + interior + m * _tau(1 - saturados) * 2.0 ** -q
    return m * m / (2 * log(2) * denominador)
