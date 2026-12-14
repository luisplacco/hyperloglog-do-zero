# Do artigo de Ertl ao código do Redis

A referência é o arquivo [hyperloglog.c do Redis 7.2.4](https://github.com/redis/redis/blob/d2c8a4b91e8c0e6aefd1f5bc0bf582cddbe046b7/src/hyperloglog.c).
As linhas citadas pertencem a esse commit.

| Etapa | Redis | Neste projeto |
|---|---|---|
| Dimensões | [Linhas 188–193](https://github.com/redis/redis/blob/d2c8a4b91e8c0e6aefd1f5bc0bf582cddbe046b7/src/hyperloglog.c#L188-L193) fixam p = 14 e seis bits por registro denso | p de 4 a 18, um byte por registro |
| Hash e posto | [hllPatLen](https://github.com/redis/redis/blob/d2c8a4b91e8c0e6aefd1f5bc0bf582cddbe046b7/src/hyperloglog.c#L433-L463) usa MurmurHash64A e seleciona o registro pelos bits baixos | BLAKE2b de oito bytes e índice pelos bits altos |
| Estimativa | [hllCount](https://github.com/redis/redis/blob/d2c8a4b91e8c0e6aefd1f5bc0bf582cddbe046b7/src/hyperloglog.c#L966-L997) conta as frequências dos postos, aplica duas correções e arredonda | [ertl](../hll/estimadores.py) calcula a soma ponderada diretamente e mantém a parte fracionária |

As diferenças de hash, ordem dos bits e codificação impedem intercambiar os
vetores de registros com o Redis. A comparação é de algoritmos. Os números do
[experimento](resultados.md) vêm das duas implementações em Python.

## O que o histograma conserva

Chame de C[r] o número de registros com posto r. A soma de todos os C[r]
deve ser m. Para estimar a quantidade, basta saber quantas vezes cada posto
ocorre. Para unir resumos, a posição de cada registro ainda importa.

O Algoritmo 6 de Ertl trata separadamente a massa de registros vazios e a
dos que chegaram ao posto máximo. Com q bits de sufixo, o denominador é

```text
m σ(C[0]/m) + Σ C[r] 2^(−r) + m 2^(−q) τ(1 − C[q+1]/m)
```

A soma percorre r de 1 a q. O numerador é m² / (2 ln 2). As funções σ e τ
são séries. A implementação encerra a soma quando o próximo termo já não
altera o valor em ponto flutuante. Um vetor vazio dá zero. Se todos os
registros saturarem, a estimativa de Ertl tende a infinito.
[Ertl, equação 32 e Algoritmo 6](https://arxiv.org/pdf/1702.01284)

## A troca de fórmula

A contagem linear funciona especialmente bem quando há muitos registros
vazios. A escolha de quando sair dela afeta o viés da versão clássica.
A decisão usa uma estimativa aleatória do total. Por isso, dados com o
mesmo número de chaves podem seguir caminhos diferentes. O experimento
mede a frequência dessa troca para p = 12. Outro caminho estudado na
literatura usa limiares e correções empíricas em função da precisão.
[Heule, Nunkesser e Hall, 2013](https://research.google.com/pubs/archive/40671.pdf)
