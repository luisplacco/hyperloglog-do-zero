"""HyperLogLog didático com hashes de 64 bits e um byte por registro."""

from hashlib import blake2b

from .estimadores import classico, ertl


class HyperLogLog:
    """Contador aproximado de valores distintos representados por bytes."""

    def __init__(self, p: int = 12):
        if not isinstance(p, int) or not 4 <= p <= 18:
            raise ValueError("a precisão p deve ser um inteiro entre 4 e 18")
        self._p = p
        self._registros = bytearray(1 << p)

    @property
    def p(self) -> int:
        return self._p

    @property
    def registros(self) -> bytes:
        """Cópia imutável dos máximos, na ordem dos prefixos."""
        return bytes(self._registros)

    def adicionar(self, item: bytes) -> None:
        if not isinstance(item, bytes):
            raise TypeError("forneça bytes, por exemplo texto.encode('utf-8')")
        digest = blake2b(item, digest_size=8).digest()
        self._adicionar_hash(int.from_bytes(digest, "big"))

    def _adicionar_hash(self, valor: int) -> None:
        q = 64 - self.p
        indice = valor >> q
        sufixo = valor & ((1 << q) - 1)
        posto = q - sufixo.bit_length() + 1
        if posto > self._registros[indice]:
            self._registros[indice] = posto

    def unir(self, outro: "HyperLogLog") -> "HyperLogLog":
        """Devolve a união sem modificar os dois contadores."""
        if self.p != outro.p:
            raise ValueError("reduza os dois contadores à mesma precisão antes de unir")
        resultado = HyperLogLog(self.p)
        for i, (a, b) in enumerate(zip(self._registros, outro._registros)):
            resultado._registros[i] = max(a, b)
        return resultado

    def reduzir(self, p: int) -> "HyperLogLog":
        """Reagrupa registros e recupera o posto que o prefixo menor teria produzido."""
        resultado = HyperLogLog(p)
        if p > self.p:
            raise ValueError("aumentar a precisão requer reler os itens")
        bits = self.p - p
        mascara = (1 << bits) - 1
        for indice, posto in enumerate(self._registros):
            if not posto:
                continue
            extra = indice & mascara
            if extra:
                novo_posto = bits - extra.bit_length() + 1
            else:
                novo_posto = bits + posto
            destino = indice >> bits
            resultado._registros[destino] = max(resultado._registros[destino], novo_posto)
        return resultado

    def estimar(self, metodo: str = "ertl") -> float:
        """Devolve uma estimativa sem arredondamento."""
        if metodo == "ertl":
            return ertl(self._registros, 64 - self.p)
        if metodo == "classico":
            return classico(self._registros)
        raise ValueError("método desconhecido, escolha 'ertl' ou 'classico'")
