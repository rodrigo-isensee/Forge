---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promocao-prova-da-rodada
commit: 7171db7a7449c3f9d126f608a0cc570c060d0b66
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049 fechar-promocao-prova-da-rodada (E1.4200, PR 1889)

- ci: 7171db7a7449c3f9d126f608a0cc570c060d0b66 verde

afrouxamento real: não. O P6 ficou mais estrito (exige a rodada `pull_request` do PR de promoção e relê base e head); o passo 6 não mudou; o `gh` falso de `tests/test_fechar.py` segue exigindo uma base por ramo (`homolog` em `promocao/`, `develop` nos demais); a spec antiga de mutantes só foi realinhada à linha mudada.

Reprovado por um critério: os caminhos de recusa param sem mesclar, mas a mensagem não diz o próximo passo (A1). A regra de promoção em si funciona.

## Achados
- A1 (bloqueante) bin/forge-fechar:2175 · A parada do P6 (base, head ou leitura do PR) diz a causa, não o próximo passo; idem a "sem rodada de PR", a "é também de outro PR" e as leituras de rodadas e PRs que falham. O critério de E1.4200 pede o próximo passo em cada uma.
- A2 (recomendado) bin/forge-fechar:2162 · PR de promoção fechado sem merge: o P5 abre outro no mesmo commit e o P6 recusa sempre; reabrir o antigo não resolve, o novo fechado conta. Sonda no gh falso. Saída vista no código: marca em outro commit.

## Critério → teste → resultado
Classe `PromocaoCheckDeOutraRodada` de `tests/test_fechar_checks_do_head.py`, com o `gh` falso.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 rodada do PR de promoção promove | test_rodada_do_pr_de_promocao_mescla | um merge, preso à marca | passou |
| CA-2 rodada alheia para sem mesclar | test_verde_sem_rodada_do_pr_de_promocao_para; test_verde_de_fora_nao_cobre_o_do_pr_rodando; test_segundo_pr_do_ramo_no_mesmo_sha_para | sem rodada, push, dispatch, outra base, outro PR, outro ramo | passou; vermelho na base |
| CA-3 base trocada para | test_pr_que_mudou_de_base_ou_de_head_ou_ilegivel_nao_mescla | base `develop` na releitura | passou; vermelho na base |
| CA-4 head trocado para | o mesmo | head diferente da marca | passou; vermelho na base |
| CA-5 leitura que falha para | o mesmo; test_leitura_da_prova_que_falha_para | PR, rodadas e PRs do head | passou; vermelho na base |
| CA-6 a mensagem diz o próximo passo | leitura das mensagens e sonda | toda parada de CA-2 a CA-5 | **falhou** (A1) |
| CA-7 push cancelado segue só com os verdes do PR | test_push_cancelado_so_segue_com_os_verdes_do_pr | suíte do PR e suíte alheia | passou; vermelho na base |
| CA-8 sem promoção real, merge ou envio fora do parecer | execução só com o `gh` falso | n/a | cumprido |

## Cenários e resultado real
- Módulo no head: `Ran 38 tests in 459.009s`, `OK`.
- CI do head: suíte, mutação das duas specs do diff, python 3.14, instalação, teto de pulados, `bateria (pareceres)` e `catraca` em pass; pendente só o status de espera do parecer.
- `bin/forge-mutante --cobertura --base 7b55ce44`: as linhas de guarda mudadas (2171 e 2174) saem `coberta`. A rodada dos mutantes é a do CI.
- A1, saída da sonda (o trecho depois da causa não traz ação): `parou no passo P6: o head ae96a4fe87fb é também de outro PR (#5 (homolog, closed)); a rodada de um não prova o outro (AT2-CATRACA-OUTRA-BASE); nada foi mesclado`. A linha 2175 termina em `nada foi mesclado`; com a leitura do PR falha, ela ainda afirma que o PR "não é mais o de" o ramo, quando ele só não foi lido (`base não lida, head não lido`). Correção esperada: cada parada dizer o que fazer (rodar de novo, esperar a rodada do PR, conferir o PR). Dono: autor do PR.
- A2, sonda em duas voltas: (1) PR #5 fechado sem merge na lista, o script abre o #7 com os checks dele verdes e para em `é também de outro PR (#5 (homolog, closed))`; (2) com o antigo aberto e o que o script abriu fechado, para com o número do fechado. O corpo do PR declara a consequência e manda reabrir, mas o P5 abre o segundo PR sozinho na retomada. A mensagem de A1 para este caso não deve mandar só reabrir.

## Vermelho antes do verde
`bin/forge-testes --vermelho 7b55ce442df072f7db7e6b82c9b3e62ccc23ed94 --modulos test_fechar_checks_do_head`, `rc=0` (linhas copiadas; as 32 omitidas saem `não prova (passa na base)`):

```
vermelho: base=7b55ce442df0 head=7171db7a7449 módulos=test_fechar_checks_do_head (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-promocao-prova-da-rodada.md
...PromocaoCheckDeOutraRodada.test_leitura_da_prova_que_falha_para · H=ok · B=falha · prova (asserção)
...PromocaoCheckDeOutraRodada.test_pr_que_mudou_de_base_ou_de_head_ou_ilegivel_nao_mescla · H=ok · B=falha · prova (asserção)
...PromocaoCheckDeOutraRodada.test_push_cancelado_so_segue_com_os_verdes_do_pr · H=ok · B=falha · prova (asserção)
...PromocaoCheckDeOutraRodada.test_segundo_pr_do_ramo_no_mesmo_sha_para · H=ok · B=falha · prova (asserção)
...PromocaoCheckDeOutraRodada.test_verde_de_fora_nao_cobre_o_do_pr_rodando · H=ok · B=falha · prova (asserção)
...PromocaoCheckDeOutraRodada.test_verde_sem_rodada_do_pr_de_promocao_para · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=32; prova (asserção)=6
```

## Não verificado
Nenhuma promoção real nem leitura da plataforma com PR de promoção aberto: tudo foi medido no `gh` falso.
