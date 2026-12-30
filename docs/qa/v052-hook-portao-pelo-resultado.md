---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-portao-pelo-resultado
commit: 0b78e9a5a963832e030ebb23c34a99c48306c687
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, a trava decide pelo resultado da edição (PR 2018, E900.1187)

Revalidação do acerto da quebra CRLF, de `6f4ffe2d71005a436f1bcd208fd201476a9afdec` a `0b78e9a5a963832e030ebb23c34a99c48306c687`. Base do PR: `7c396915357fe4fa278d5a9c1d63d08b3e13b456`. Aprovado, com dois achados recomendados de gravidade baixa, ambos de recusa a mais.

- ci: 0b78e9a5a963832e030ebb23c34a99c48306c687 verde
Lido pelo `gh pr checks 2018`; pendente só a espera do rótulo.

afrouxamento real: não. O texto cru continua lido e a leitura com a quebra simples se soma (basta uma recusar). Contra o head anterior, em 6000 sorteios: nenhuma recusa perdida e resultado igual em quebra simples.

O A1 do parecer anterior está resolvido: a edição que o hook recusa em quebra simples agora recusa também em CRLF.

## Achados
- A2 (recomendado) hooks/conformidade.py:1960 · em pedido CRLF, editar duas linhas comuns ou pôr linha após a conferida ainda recusa (em quebra simples passa), pois o texto cru segue lido; o changelog diz que outra linha segue livre, o que vale para uma linha só. Igual ao head anterior e à develop.
- A3 (recomendado) hooks/conformidade.py:2064 · em pedido CRLF, edição que traz CRLF no próprio trecho junto da linha conferida passou a recusar; o head anterior e a develop deixavam. É recusa a mais, em forma que o Edit raramente usa; a recusa indica o `forge-check anotar`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Edição proibida em CRLF recusa nas três leituras | CT-10 | quebra CRLF | passou |
| Sem perder recusa do head anterior | CT-10, CT-13 | quebra LF e CRLF | passou |
| Edição legítima em CRLF | CT-11 | outra linha, uma ou duas linhas, acréscimo | passou em uma linha; o resto é o A2 |
| Edição em quebra simples segue igual | CT-12, CT-13 | quebra LF | passou |
| Custo dentro do prazo do hook | CT-14 | pedido grande, 301 edições | passou |

## Cenários e resultado real
O hook chamado com entrada de mentira, em repositório de mentira no TMPDIR, no head anterior (`6f4ffe2d`) e no head. Saída: 0 libera, 2 recusa.

| CT | Caso (Edit) | Anterior LF / CRLF | Head LF / CRLF |
|---|---|---|---|
| CT-10 | proibida: junta a linha conferida na de cima | 2 / 0 | 2 / 2 |
| CT-10 | proibida: apaga a decisão | 2 / 2 | 2 / 2 |
| CT-10 | proibida: duas linhas sobre a conferida | 2 / 2 | 2 / 2 |
| CT-10 | proibida: forma a decisão | 2 / 0 | 2 / 2 |
| CT-11 | legítima: trecho de uma linha, outra linha | 0 / 0 | 0 / 0 |
| CT-11 | legítima: linha nova no fim | 0 / 0 | 0 / 0 |
| CT-11 | legítima: duas linhas comuns | 0 / 2 | 0 / 2 |
| CT-11 | legítima: linha nova depois da conferida | 0 / 2 | 0 / 2 |

- CT-12, teste do autor `tests/test_portao_pelo_resultado.py`: `Ran 4 tests`, `OK`. Os outros módulos ficam com o CI, pela carga da máquina.
- CT-13, sorteio nas três funções (6000 casos, LF e CRLF): `recusas_perdidas=0 LF_diferente=0`; nenhum caso em que a quebra simples recusa e o CRLF libera; as recusas novas em CRLF acompanham a quebra simples. Sobram 483 casos da decisão do dono em que só o CRLF recusa (a classe do A2).
- CT-13, contra a develop: há CRLF (103) e LF (229) que a develop recusava na decisão do dono e o head libera. Não vêm deste trecho, e em nenhum deles a troca literal forma ou tira a linha (ou o trecho nem existe).
- CT-14: pedido de 187 KB em CRLF, 301 edições: 0,18 s antes e 0,32 s agora; o prazo do hook é 10 s.
- Teste de negócio do A2 e do A3: não (não muda tela, API, quem vê o quê, dado pessoal nem cálculo).

## Vermelho antes do verde
Só o módulo pedido no brief. Os testes novos deste trecho estão nos outros dois módulos; o vermelho deles não foi rodado aqui, e o CT-10 mostra a mesma falha no head anterior.

```
vermelho: base=7c396915357f head=0b78e9a5a963 módulos=test_portao_pelo_resultado (restrito por --modulos)
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_a_linha_que_so_aparece_no_resultado_recusa · H=ok · B=falha · prova (asserção)
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_edicao_que_nao_acrescenta_portao_segue_livre · H=ok · B=ok · não prova (passa na base)
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_o_que_o_texto_da_edicao_ja_recusava_segue_recusando · H=ok · B=ok · não prova (passa na base)
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_pedido_com_quebra_dupla_recusa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=2
```

## Mutação
Rodada do CI no mesmo sha, sem rodada local: os cinco jobs "mutação (specs do diff)" verdes. `bin/forge-mutante --cobertura --base e1d7b3066d16792e0bfae38273d6b50f2637b7cd` listou uma condição Python nova (`hooks/conformidade.py:2064`) como `coberta`; a de `:1960` tem mutantes declarados em `tests/mutantes/v052-hook-edicao-texto-vazio.json`.
