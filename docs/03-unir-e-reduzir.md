# Unir contadores com sobreposição

Cada registro guarda um máximo. Portanto o máximo dos dois resultados
parciais é o máximo de todos os itens que caíram naquela posição. Essa
identidade dá a mesma tabela que uma passagem sobre a união dos fluxos,
inclusive quando uma chave aparece nas duas origens. A estimativa ainda
tem seu erro estatístico.

Na implementação, `a.unir(b)` produz um novo contador. Trocar a ordem,
agrupar em outra sequência ou reaplicar o mesmo resumo preserva o vetor
final. São as propriedades de comutatividade, associatividade e idempotência.
Elas permitem combinar resultados de vários servidores e receber um lote
repetido. Todos precisam usar a mesma função de hash, a mesma representação
das chaves e a mesma precisão de destino.

## E se os tamanhos forem diferentes?

Para passar de p = 6 a p = 4, os dois últimos bits do índice antigo
viram os primeiros bits do novo sufixo. Considere três registros ocupados.

| Índice antigo | Posto antigo | Índice novo | Posto recalculado | Motivo |
|---|---:|---|---:|---|
| 101100 | 3 | 1011 | 5 | Os dois zeros prolongam a sequência original |
| 101101 | 8 | 1011 | 2 | O primeiro 1 já aparece em 01 |
| 101110 | 7 | 1011 | 1 | O sufixo agora começa com 1 |

O registro 1011 recebe o máximo recalculado, 5. Tomar o máximo dos postos
originais daria 8. Um registro vazio é ignorado, pois nenhum item gerou
aquele prefixo. Esta é a razão de `reduzir` precisar conhecer a posição
dos registros.

A redução é exata no sentido de reproduzir o estado que uma passagem direta
na precisão menor produziria. Os testes comparam os vetores inteiros, inclusive
com sufixos só de zeros. Para recuperar uma precisão maior seria necessário
reler as chaves ou reter informação adicional.

[Implementação](../hll/__init__.py) · [Testes](../tests/test_hll.py)
