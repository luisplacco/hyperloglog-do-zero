import subprocess
import sys
import unittest


def executar(dados, *opcoes):
    return subprocess.run(
        [sys.executable, "-m", "hll", *opcoes],
        input=dados,
        capture_output=True,
    )


class TestTerminal(unittest.TestCase):
    def test_sem_linhas(self):
        self.assertEqual(executar(b"").stdout.strip(), b"0")

    def test_linhas_com_espacos_crlf_vazias_e_bytes(self):
        dados = b"abc\nabc\r\nabc \n\n\r\n\xff\n\xff"
        for metodo in ("classico", "ertl"):
            resultado = executar(dados, "--metodo", metodo)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertEqual(resultado.stdout.strip(), b"4")

    def test_precisao_invalida(self):
        resultado = executar(b"item", "-p", "20")
        self.assertEqual(resultado.returncode, 2)
        self.assertIn(b"entre 4 e 18", resultado.stderr)
