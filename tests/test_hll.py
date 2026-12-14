import math
import random
import unittest
from hashlib import blake2b

from hll import HyperLogLog
from hll.estimadores import ertl


def contar(itens, p=10):
    contador = HyperLogLog(p)
    for item in itens:
        contador.adicionar(item)
    return contador


class TestRegistros(unittest.TestCase):
    def test_precisao_e_tipo(self):
        for p in [3, 19, 4.0, "10", None]:
            with self.subTest(p=p), self.assertRaises(ValueError):
                HyperLogLog(p)
        with self.assertRaises(TypeError):
            HyperLogLog().adicionar("abc")

    def test_prefixo_e_zeros_pelo_texto_binario(self):
        for p in (4, 8, 12, 18):
            esperado = bytearray(1 << p)
            contador = HyperLogLog(p)
            for i in range(1000):
                item = str(i).encode()
                contador.adicionar(item)
                digest = blake2b(item, digest_size=8).digest()
                bits = "".join(f"{b:08b}" for b in digest)
                indice = int(bits[:p], 2)
                posto = (bits[p:] + "1").index("1") + 1
                esperado[indice] = max(esperado[indice], posto)
            self.assertEqual(contador.registros, esperado)

    def test_zero_e_posto_maximo(self):
        contador = HyperLogLog(4)
        contador._adicionar_hash(0)
        contador._adicionar_hash(1)
        contador._adicionar_hash((1 << 64) - 1)
        self.assertEqual(contador.registros, bytes([61] + [0] * 14 + [1]))

    def test_ordem_e_repeticoes(self):
        itens = [str(i).encode() for i in range(2000)]
        self.assertEqual(contar(itens).registros, contar(reversed(itens * 3)).registros)

    def test_uniao_com_sobreposicao(self):
        itens = [str(i).encode() for i in range(5000)]
        a = contar(itens[:3200])
        b = contar(itens[1200:])
        antes = a.registros, b.registros
        unido = a.unir(b)
        self.assertEqual(unido.registros, contar(itens).registros)
        self.assertEqual(unido.registros, b.unir(a).registros)
        self.assertEqual(unido.registros, unido.unir(a).registros)
        self.assertEqual(antes, (a.registros, b.registros))

    def test_uniao_associativa(self):
        a, b, c = [contar([item]) for item in (b"a", b"b", b"c")]
        self.assertEqual(a.unir(b).unir(c).registros, a.unir(b.unir(c)).registros)

    def test_reducao_eq_ao_fluxo_direto(self):
        rnd = random.Random(42)
        itens = [rnd.randbytes(7) for _ in range(5000)]
        for quantidade in [0, 1, 20, len(itens)]:
            entrada = itens[:quantidade]
            maior = contar(entrada, 14)
            for p in (4, 7, 11, 13, 14):
                with self.subTest(quantidade=quantidade, p=p):
                    self.assertEqual(maior.reduzir(p).registros, contar(entrada, p).registros)

    def test_reducao_preserva_sufixo_nulo(self):
        maior = HyperLogLog(18)
        maior._adicionar_hash(0)
        self.assertEqual(maior.reduzir(4).registros, bytes([61] + [0] * 15))

    def test_precisoes_incompativeis(self):
        with self.assertRaises(ValueError):
            HyperLogLog(8).unir(HyperLogLog(10))
        with self.assertRaises(ValueError):
            HyperLogLog(8).reduzir(9)


class TestEstimadores(unittest.TestCase):
    def test_vazio_e_um_distinto(self):
        for metodo in ("classico", "ertl"):
            self.assertEqual(HyperLogLog().estimar(metodo), 0)
            self.assertAlmostEqual(contar([b""] * 10).estimar(metodo), 1, delta=0.002)

    def test_contagem_linear_exata_com_dois_registros_ocupados(self):
        contador = HyperLogLog(4)
        contador._adicionar_hash(1 << 59)
        contador._adicionar_hash(3 << 59)
        self.assertAlmostEqual(contador.estimar("classico"), 16 * math.log(16 / 14))

    def test_posto_uniforme_sem_correcao(self):
        for p, alfa in [(4, 0.673), (5, 0.697), (6, 0.709), (7, 0.7213 / (1 + 1.079 / 128))]:
            contador = HyperLogLog(p)
            for indice in range(1 << p):
                contador._adicionar_hash((indice << (64 - p)) + (1 << (64 - p - 3)))
            self.assertAlmostEqual(contador.estimar("classico"), alfa * (1 << p) * 8)
            self.assertAlmostEqual(contador.estimar("ertl"), (1 << p) * 8 / (2 * math.log(2)))

    def test_saturacao_parcial_e_total(self):
        contador = HyperLogLog(4)
        for i in range(16):
            contador._adicionar_hash(i << 60)
            if i < 15:
                self.assertTrue(math.isfinite(contador.estimar()))
        self.assertEqual(contador.estimar(), math.inf)

    def test_series_de_ertl_com_os_dois_extremos_ocupados(self):
        # Sufixo curto para que a contribuição dos saturados seja mensurável.
        registros = bytearray([0, 1, 2, 4] * 4)
        sigma = 0.25 + math.fsum(2 ** (k - 1) * 0.25 ** (2 ** k) for k in range(1, 20))
        cauda = math.fsum(2.0 ** -k * (1 - 0.75 ** (2.0 ** -k)) ** 2 for k in range(1, 40))
        tau = (0.25 - cauda) / 3
        denominador = 16 * sigma + 4 / 2 + 4 / 4 + 16 * tau / 8
        esperado = 16**2 / (2 * math.log(2) * denominador)
        self.assertAlmostEqual(ertl(registros, q=3), esperado, places=12)

    def test_metodo_invalido(self):
        with self.assertRaises(ValueError):
            HyperLogLog().estimar("inexistente")
