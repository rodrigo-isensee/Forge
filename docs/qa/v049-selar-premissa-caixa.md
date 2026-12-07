---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-caixa
commit: ae5dba1027447dacaac67e324babf4b76938a042
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 pergunta aberta casa a etapa sem caixa e só avisa no rótulo (E1.836, PR 1295)

Escopo: diff `399f3d81..ae5dba10` (1 commit): `premissa_da_pergunta_aberta` em `bin/forge-check`, 2 testes em `SelarPerguntaAberta`, spec de mutantes e changelog. Obrigação: E1.832 (furos A1 e A3 do parecer de segurança do PR 1293).

- ci: ae5dba1027447dacaac67e324babf4b76938a042 verde

`gh pr checks 1295`: tudo verde no run do head fora `bateria (espera parecer)`, `catraca` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo.

## Achados
- A1 (bloqueante) bin/forge-check:10421 · pergunta tipo=afrouxa-regra de negócio com a palavra "rótulo" no texto ("E1.1: o rótulo do campo pode ficar opcional?") só avisa (rc=0, sondado S1); o pedido E1.832 manda recusar a de negócio. Exigir `afrouxa-regra` fora do prefixo do tipo.
- A2 (recomendado) bin/forge-check:10421 · "aplica o afrouxa-regra?" sem a palavra rótulo reprova (rc=1); procurar também `afrouxa-regra` depois do cabeçalho do tipo fecha A1 e este.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| etapa casa sem caixa (E1.832 A1) | SelarPerguntaAberta.test_etapa_em_minuscula_na_pergunta_reprova (mutante da casa sem caixa, 10416) | `e1.1` minúscula | passou; vermelho na base |
| pergunta do rótulo só avisa | SelarPerguntaAberta.test_pergunta_de_afrouxa_regra_so_avisa (mutantes das linhas 10421 a 10424) | tipo afrouxa-regra com rótulo | passou |
| afrouxa-regra sem rótulo reprova | SelarPerguntaAberta.test_afrouxa_regra_sem_o_rotulo_reprova (mutante do rótulo, 10421) | pergunta de exceção ou guarda sem a palavra | passou; vermelho na base |
| afrouxa-regra de negócio com "rótulo" solto reprova | sonda S1 (sem teste no diff) | palavra por acaso | FALHOU: rc=0, só avisa |
| respondida, outra etapa, subetapa, pedido sem pergunta selam | test_pergunta_respondida_ou_de_outra_etapa_sela (mutantes das linhas 10416 e 10419) | E1.10 e E1.1.3 contra E1.1 | passou |
| várias perguntas | test_pergunta_aberta_sobre_a_etapa_reprova e a da afrouxa-regra (uma linha de premissa por pergunta) | n/a | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 399f3d816b5861d63f280a956935f9a6ff335ad4 --modulos test_selo_e_entrega` (rc=0):
```
vermelho: base=399f3d816b58 head=ae5dba102744 módulos=test_selo_e_entrega (restrito por --modulos)
tests.test_selo_e_entrega.SelarPerguntaAberta.test_afrouxa_regra_sem_o_rotulo_reprova · H=ok · B=falha · prova (asserção)
tests.test_selo_e_entrega.SelarPerguntaAberta.test_etapa_em_minuscula_na_pergunta_reprova · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=226; prova (asserção)=2
```
Os 2 testes novos caem na base e passam no head; nenhum teste cai no head.

## Mutação
`bin/forge-mutante tests/mutantes/v049-selar-premissa-aberta.json` (rc=0): 9 mutantes, 9 morreram (linhas 10414 a 10424). `--cobertura --base 399f3d81` lista só `bin/forge-check:10421` como coberta pelos mutantes da guarda do tipo e do rótulo; nenhuma guarda descoberta. Os mutantes só provam o que a guarda atual faz; não cobrem o A1.

## Sondas (fixture de `SelarPerguntaAberta`, `Cobre: E1.1`, tipo=afrouxa-regra)
- S1 · "E1.1: o rótulo do campo pode ficar opcional? ..." · espera rc=1 · obtido rc=0 (aviso)
- S2 · "E1.1: o campo nome pode ficar opcional? ..." · rc=1, ok
- S3 · "E1.1: aplica o rótulo afrouxa-regra? ..." · rc=0 (aviso), ok
- S4 · "E1.10: aplica o rótulo? ..." · rc=0, ok (outra etapa)
- S5 · "E1.1.3: libera a guarda? ..." · rc=0, ok (subetapa)

## Parecer
Reprovado no head ae5dba10. A etapa sem caixa e a pergunta sem rótulo estão corretas e provadas (vermelho na base, 9 mutantes mortos). Resta o A1: a palavra "rótulo" em qualquer sentido ainda devolve o aviso à pergunta de negócio. Volta ao autor da E1.832, com S1 virando teste que reprova; coincide com o A1 do review (E1.835).
