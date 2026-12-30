---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-portao-pelo-resultado
commit: e1d7b3066d16792e0bfae38273d6b50f2637b7cd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, a trava decide pelo resultado da edição (PR 2018, E900.1177)

Base: `7c396915357fe4fa278d5a9c1d63d08b3e13b456`. Aprovado, com um achado recomendado de gravidade baixa, que já existe na develop.

- ci: e1d7b3066d16792e0bfae38273d6b50f2637b7cd verde
Lido pelo `gh pr checks 2018`; pendentes só as esperas de parecer e de rótulo.

afrouxamento real: não. As leituras novas se somam às de antes (basta uma recusar), e a leitura sem a quebra de linha dá o mesmo texto da base em 200000 comparações sorteadas. O rótulo que a catraca pede vem de o PR tocar arquivo de controle.

## Achados
- A1 (recomendado) hooks/conformidade.py:1974 · em pedido com quebra CRLF, a linha protegida e a decisão do dono não recebem a leitura nova, pois não normalizam a quebra como a de portão faz; igual à develop, sem regressão. Vale normalizar nas duas, com teste.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1075, linha protegida pelo resultado | CT-01, CT-02 | quebra LF e CRLF | passou em LF; CRLF é o A1 |
| E900.1076, decisão do dono pelo resultado | CT-03, CT-04 | quebra LF e CRLF | passou em LF; CRLF é o A1 |
| E900.1079, linha de portão pelo resultado | CT-05, CT-06, CT-07 | quebra LF e CRLF | passou |
| Edição legítima segue livre | CT-02, CT-04, CT-06 | outra linha, acréscimo no fim | passou |
| A recusa diz como corrigir | CT-08 | n/a | passou |
| Nenhum controle mais fraco | CT-09 | n/a | passou |

## Cenários e resultado real
Sonda própria: o mesmo caso no hook da base e no do head, em repositório de mentira no TMPDIR. Saída do hook: 0 libera, 2 recusa.

| CT | Caso | Base | Head |
|---|---|---|---|
| CT-01 | linha protegida, edição proibida (LF) | 0 | 2 |
| CT-02 | linha protegida, edição legítima em outra linha e acréscimo | 0 | 0 |
| CT-03 | decisão do dono, edição proibida (LF) | 0 | 2 |
| CT-04 | decisão do dono, edição legítima (LF e CRLF) | 0 | 0 |
| CT-05 | linha de portão, edição proibida (LF e CRLF) | 0 | 2 |
| CT-06 | linha de portão, edição legítima (LF e CRLF) | 0 | 0 |
| CT-07 | teste do autor `tests/test_portao_pelo_resultado.py` | ver abaixo | 4 de 4 ok |

- CT-08: as três recusas trazem "Corrigir:" com o comando do `forge-check` que grava ou acrescenta a linha.
- CT-09: `edicoes_em_ordem` sem a quebra, base contra head: `comparacoes 200000 diferem 0`.
- A1, medido: a ferramenta Edit, num arquivo de rascunho CRLF, aplicou a leitura da quebra; nesse formato o head libera o que recusa em LF, como a base. Linha legítima em CRLF segue livre.
- Teste de negócio do A1: não (não muda tela, API, quem vê o quê, dado pessoal nem cálculo).

## Vermelho antes do verde
Só o módulo pedido no brief, por causa da carga da máquina. Os outros dois módulos ficam com o CI.

```
vermelho: base=7c396915357f head=e1d7b3066d16 módulos=test_portao_pelo_resultado (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-portao-pelo-resultado.md, docs/hooks.md, hooks/conformidade.py
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_a_linha_que_so_aparece_no_resultado_recusa · H=ok · B=falha · prova (asserção)
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_edicao_que_nao_acrescenta_portao_segue_livre · H=ok · B=ok · não prova (passa na base)
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_o_que_o_texto_da_edicao_ja_recusava_segue_recusando · H=ok · B=ok · não prova (passa na base)
tests.test_portao_pelo_resultado.PortaoPeloResultado.test_pedido_com_quebra_dupla_recusa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=2
```

## Mutação
Rodada do CI no mesmo sha, sem rodada local: os cinco jobs "mutação (specs do diff)" verdes (`v048-historico-sem-remover-selo`, `v052-hook-aspas-na-linha-protegida`, `v052-hook-decisao-por-juncao`, `v052-hook-edicao-texto-vazio`, `v052-hook-portao-pelo-resultado`). `bin/forge-mutante --cobertura --base 7c396915357fe4fa278d5a9c1d63d08b3e13b456` listou toda condição mudada como `coberta`.
