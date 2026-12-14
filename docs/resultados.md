# Quanto erro cabe em cada orçamento de memória?

Cada ponto reúne 128 fluxos. Para cada fluxo, o erro relativo é estimativa / total real − 1.
O viés é a média desses erros. O desvio amostral mede a dispersão entre fluxos.
O REQM é a raiz do erro quadrático médio relativo e combina viés e dispersão.

## Desvio relativo com 65.536 chaves distintas

| p | Bytes de registros | Referência 1,04/√m | Clássico | Ertl |
|---:|---:|---:|---:|---:|
| 8 | 256 | 6,50% | 6,84% | 6,87% |
| 10 | 1.024 | 3,25% | 3,48% | 3,49% |
| 12 | 4.096 | 1,62% | 1,71% | 1,71% |

## Da faixa pequena à faixa assintótica

Em negrito, n = 2,5 × m. O método clássico decide a troca pelo valor bruto estimado.
Assim, fluxos de mesmo tamanho podem cair em lados diferentes da troca.

### p = 8 (256 registros)

| Distintos | Viés clássico | REQM clássico | Viés Ertl | REQM Ertl |
|---:|---:|---:|---:|---:|
| 32 | 0,61% | 3,93% | 0,61% | 3,93% |
| 256 | 0,31% | 5,64% | 0,13% | 5,04% |
| **640** | 1,73% | 7,07% | 0,52% | 5,97% |
| 1.024 | 0,32% | 5,39% | 0,53% | 5,50% |
| 2.560 | 0,65% | 5,84% | 1,08% | 5,93% |
| 4.096 | -0,26% | 5,80% | 0,17% | 5,83% |
| 10.240 | -0,12% | 5,91% | 0,30% | 5,94% |
| 65.536 | -0,51% | 6,83% | -0,09% | 6,84% |

### p = 10 (1.024 registros)

| Distintos | Viés clássico | REQM clássico | Viés Ertl | REQM Ertl |
|---:|---:|---:|---:|---:|
| 32 | -0,17% | 2,38% | -0,17% | 2,38% |
| 256 | 0,09% | 2,43% | 0,10% | 2,41% |
| 640 | 0,00% | 2,51% | 0,03% | 2,39% |
| 1.024 | 0,19% | 2,47% | 0,20% | 2,27% |
| **2.560** | 2,28% | 3,85% | 0,37% | 2,59% |
| 4.096 | 0,27% | 2,94% | 0,19% | 2,98% |
| 10.240 | 0,43% | 3,11% | 0,54% | 3,13% |
| 65.536 | -0,15% | 3,47% | -0,04% | 3,47% |

### p = 12 (4.096 registros)

| Distintos | Viés clássico | REQM clássico | Viés Ertl | REQM Ertl |
|---:|---:|---:|---:|---:|
| 32 | 0,10% | 0,92% | 0,10% | 0,92% |
| 256 | -0,06% | 1,14% | -0,06% | 1,14% |
| 640 | -0,10% | 1,19% | -0,10% | 1,19% |
| 1.024 | -0,09% | 1,08% | -0,09% | 1,08% |
| 2.560 | 0,13% | 1,20% | 0,13% | 1,13% |
| 4.096 | 0,12% | 1,24% | 0,11% | 1,12% |
| **10.240** | 2,48% | 2,85% | 0,12% | 1,46% |
| 65.536 | -0,01% | 1,71% | 0,02% | 1,71% |

## Onde ocorre a troca de fórmula?

Com p = 12, cada linha indica quantos fluxos ainda usam contagem linear e o viés
médio dos dois métodos considerando todos os fluxos, inclusive os que já trocaram.

| Distintos | Fluxos com contagem linear | Viés clássico | Viés Ertl |
|---:|---:|---:|---:|
| 9.000 | 128/128 | 0,20% | 0,13% |
| 9.200 | 128/128 | 0,17% | 0,11% |
| 9.400 | 128/128 | 0,11% | 0,08% |
| 9.600 | 128/128 | 0,12% | 0,09% |
| 9.800 | 111/128 | 0,48% | 0,13% |
| 10.000 | 51/128 | 1,70% | 0,16% |
| 10.200 | 4/128 | 2,45% | 0,13% |
| 10.400 | 0/128 | 2,36% | 0,13% |
| 10.600 | 0/128 | 2,19% | 0,14% |
| 10.800 | 0/128 | 2,02% | 0,13% |
| 11.000 | 0/128 | 1,89% | 0,15% |

## Reprodução

Na raiz, execute `python -m experimentos.medir`. Cada chave tem dois inteiros de quatro bytes
em ordem big-endian, primeiro o número do fluxo a partir de zero, depois o índice de 0 a n − 1.
As chaves de cada fluxo são únicas por construção. O total exato vem desse intervalo.
As precisões menores vêm da redução dos mesmos registros, e os métodos usam os mesmos hashes.
Os tamanhos de um mesmo fluxo são prefixos aninhados, portanto as linhas são correlacionadas.
A memória informada cobre o vetor de registros. A execução também usa objetos Python e temporários.
