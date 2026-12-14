# HyperLogLog do zero

**Quantos valores diferentes passaram por um fluxo?** Este estudo em Python
implementa dois estimadores de cardinalidade, compara suas respostas nos mesmos
dados e acompanha a lógica usada no código do Redis. Inclui um contador de
linhas distintas para o terminal. Tudo usa a biblioteca padrão do Python 3.10+.

## Experimente no terminal

Na raiz do repositório, com PowerShell:

```powershell
'azul', 'verde', 'azul' | python -m hll
```

Em Linux e macOS:

```bash
printf 'azul\nverde\nazul\n' | python3 -m hll
```

O resultado desse exemplo é `2`. A saída é uma estimativa arredondada. Cada linha
é uma chave em bytes. O leitor remove LF ou CRLF e preserva espaços, linhas
vazias e diferenças entre maiúsculas e minúsculas. Use `-p 10` para um vetor
de 1.024 bytes ou `--metodo classico` para trocar o estimador padrão de Ertl.

## O que acontece na troca de fórmula?

Na variante clássica, uma estimativa bruta decide quando deixar a contagem linear.
Com 4.096 registros e 10.000 chaves distintas, **51 dos 128 fluxos** ainda
usavam contagem linear. Com 10.400 chaves, todos já tinham trocado.

| Chaves distintas | Viés clássico | Viés Ertl |
|---:|---:|---:|
| 9.600 | +0,12% | +0,09% |
| 10.000 | +1,70% | +0,16% |
| 10.240 | +2,48% | +0,12% |
| 65.536 | −0,01% | +0,02% |

O viés mede a média dos erros com sinal. Erros para cima e para baixo podem
se cancelar. Com 65.536 chaves, o desvio relativo medido foi **1,71%** nos
dois métodos. Os dados são sintéticos e cada linha resume 128 fluxos.
[Resultados completos, dispersão e protocolo](docs/resultados.md)

## Dois servidores com 5.000 chaves em comum

```python
from hll import HyperLogLog

a, b = HyperLogLog(), HyperLogLog()
for i in range(10_000):
    a.adicionar(str(i).encode())
for i in range(5_000, 15_000):
    b.adicionar(str(i).encode())

print(round(a.estimar()), round(b.estimar()))  # 9809 9870
print(round(a.unir(b).estimar()))              # 14868 para 15000 distintos
```

Cada servidor conserva um resumo. Somar as estimativas contaria a interseção
duas vezes. A união toma o maior valor em cada posição e reproduz os registros
que uma única passagem pelos dois fluxos produziria. Para combinar precisões
diferentes, use `maior.reduzir(menor.p).unir(menor)`.

## Leitura guiada

1. [Contar sem guardar cada chave](docs/01-contar-sem-guardar.md) explica o posto, a média harmônica e o custo.
2. [Do artigo de Ertl ao código do Redis](docs/02-do-artigo-ao-redis.md) compara o estimador com a versão 7.2.4 do Redis.
3. [Unir e reduzir](docs/03-unir-e-reduzir.md) mostra por que perder bits do índice pode mudar o posto.

## Reproduzir

```bash
python -m unittest discover -v
python -m experimentos.medir
```

O segundo comando recalcula [o relatório](docs/resultados.md) com 8.388.608
chaves distintas distribuídas em 128 fluxos. O vetor usa um byte por registro.
A memória total inclui o interpretador e os dados temporários. A validação
local desta versão usou Python 3.14.

[Licença MIT](LICENSE)
