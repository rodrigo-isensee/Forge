---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-lentos-placar
commit: 76f94bbab2c658f56be8d8918459409ba1d26407
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, placar dos 20 testes mais lentos (PR 2118, E900.1952)

- ci: 76f94bbab2c658f56be8d8918459409ba1d26407 verde

Lido: o diff inteiro contra a `develop` (`bc1dc22b04b20ece3b6363209b10e99805f423ad`), dois arquivos de texto: `docs/engineering/testes-mais-lentos.md` e o fragmento em `changelog.d/`.

## Achados
- A1 (recomendado) docs/engineering/testes-mais-lentos.md:37 · os "perto de 15%" não são do `test_fechar`: no review do PR 2064 são da família `test_fechar*` e `test_mescla*` somada, e o mesmo review diz que por módulo uma rodada não prova; dizer "da família" aqui e na linha 50
- A2 (recomendado) docs/engineering/testes-mais-lentos.md:15 · 596 são unidades, não módulos (módulos são 571; as somas conferem); e parte do aumento de 665 para 725 unidades vem da divisão de três módulos nos pesos (23 unidades), não de suíte maior
- A3 (recomendado) docs/engineering/testes-mais-lentos.md:61 · "A tabela acima é a medida anterior a este corte" deixou de valer: a tabela agora traz também a medida de 02/01, posterior ao corte; trocar por "a coluna 31/12 acima"

## Parecer
**Aprovado.** A conta fecha, os números batem com a fonte e o texto avisa o que a medida não mostra. Os três recomendados são de redação e não mudam a conta nem as medianas.

afrouxamento real: não. Só documento: nenhum teste, asserção, guarda, peso ou regra muda.

### A conta
- Feitas: 2, 3, 5, 7, 9, 10, 13, 14, 16 e 18 (10). Paradas: 1, 4, 6, 8, 11, 12, 15, 17, 19 e 20 (10). Toda linha traz o PR ou a etapa (as fatias 11, 15 e 20 citam o review do PR 2113), e toda parada traz o motivo.
- Os PRs citados como ganho (2046, 2060, 2064, 2088, 2091, 2099, 2100, 2107, 2113 e 2117) estão mesclados na `develop`.

### Os números, contra a fonte
Duração dos jobs pela API e tempos por unidade lidos no registro dos jobs das sete rodadas citadas, recalculados por um script à parte:

| Conferido | Resultado |
| --- | --- |
| Parte mais lenta, soma e faixa das 10 partes | iguais nas seis rodadas da tabela: 659, 634, 560, 564, 477 e 489 s; 4590, 4731, 4224, 3969, 3819 e 3793 s |
| Medianas e quedas | 647 para 560 s (13%) e 4661 para 3969 s (15%) |
| Colunas "31/12" e "Hoje" | as 20 linhas batem, com o maior pedaço das unidades divididas |
| Fora da tabela | 9176, 9421, 8940, 8203, 7782 e 7157 s, iguais; o nome da contagem é o A2 |
| Unidade 10 na rodada 53281394659 | 21,5 s, igual |
| As duas rodadas de PR de 02/01 | as duas contêm `a58aeac4`, como o texto diz |

Ganhos por etapa, contra o histórico do pedido, os PRs e os pareceres:
- paradas: 6,5% e 7,0% (unidade 6), 3,2% (8), 10,3% (19), 10,1% (17), 10,4% (4), uns 10% estimados (1) e a medição recusada e não refeita (12) conferem;
- feitas: 29% (2), 21% (3), 27% (5), 82% (10), 34% a 37% (14), 16,8% (16) e 15% a 22% (18) conferem; as unidades 7 e 9 batem com o review do PR 2060;
- a unidade 13 é o A1.

### O texto promete mais do que mede?
Não. Ele diz que a máquina varia e que o ganho não se isola, deixa a rodada única fora das medianas e marca as unidades 7 e 13 como feitas sem ganho confirmado no CI. O A1 corrige a origem de um número que já vem com essa ressalva.

### O que não foi feito
Nenhuma suíte nem mutação rodou aqui: o diff não toca código nem teste, e a suíte e o check de mutação estão verdes no CI do head.
