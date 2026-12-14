# Como contar sem guardar cada chave

Um serviço recebe eventos de vários servidores. Uma pessoa pode aparecer mil
vezes no log. A pergunta é quantas pessoas distintas apareceram no intervalo.
Um conjunto de identificadores dá a resposta exata e cresce com a quantidade
de pessoas. HyperLogLog troca a exatidão por um vetor de tamanho fixo.

## Uma observação rara como pista

Imagine uma sequência de bits uniformes. A chance de começar com pelo menos
três zeros é 1/8. A de começar com dez é 1/1.024. Encontrar uma sequência
muito longa de zeros fica mais provável à medida que entram chaves distintas.
Repetir a mesma chave devolve os mesmos bits.

Confiar no maior número de zeros de todo o fluxo deixaria a estimativa muito
sensível a um evento raro. Por isso, os primeiros p bits do hash escolhem
um dos m = 2ᵖ registros. Cada registro guarda o maior posto observado no
seu grupo. O posto conta os zeros iniciais dos bits restantes e soma um.

Com p = 4, um hash que começa por `1011 001…` escolhe o registro 11 e tem
posto 3. Se o registro já vale 4, permanece em 4. O valor zero identifica
um grupo vazio. Se todos os q = 64 − p bits restantes forem zero, o posto é q + 1.

## Da tabela à estimativa

A expressão clássica combina os registros M por uma média harmônica.

```text
estimativa bruta = αₘ × m² / Σ 2^(−M[i])
```

O fator αₘ calibra a expressão. No fluxo vazio, todos os termos da soma valem
um e a fórmula bruta dá αₘ × m. Para corrigir esse comportamento, a variante
clássica aqui usa a contagem linear, m × ln(m/V), quando ainda há V registros
vazios e a estimativa bruta é no máximo 2,5 × m. A contagem linear dá zero no
fluxo vazio. A implementação usa hashes de 64 bits e omite a correção de
grande escala do algoritmo original para hashes de 32 bits.

O desvio relativo típico de referência para cardinalidades grandes é 1,04/√m.
Para chegar à metade desse desvio, a conta pede quatro vezes mais registros.
É uma previsão de dispersão entre amostras. Um fluxo individual pode errar
mais. [Flajolet et al., 2007](https://algo.inria.fr/flajolet/Publications/FlFuGaMe07.pdf)

## Quanto custa

- Adicionar um item exige ler seus bytes para calcular o hash e atualizar um registro.
- Estimar e unir custam O(m), pois percorrem o vetor.
- Cada registro ocupa um byte nesta implementação. Com p = 12, são 4.096 bytes
  para o vetor, além dos objetos Python e temporários.
- A interface de terminal lê uma linha por vez. O tamanho da maior linha também
  afeta o pico de memória.

As chaves são bytes. Defina uma codificação e uma política de normalização em
todas as origens. Por exemplo, espaços no fim de uma linha mudam seu hash.
