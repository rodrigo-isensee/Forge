---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 4e08ca8ab0c3e4816748d403d0e7ef39fcfa48d4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-entrega-escopo-lote (PR 1204, E1.342, rodada 2)

- ci: 4e08ca8ab0c3e4816748d403d0e7ef39fcfa48d4 verde

O run `CI` do `4e08ca8a` (47475283518) concluiu `success`; no head atual do PR (`04373d88`, só `docs/reviews/`, commit do review) o `gh pr checks 1204` mostra tudo verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. Suíte inteira não rodada aqui (ordem do dono).

Escopo: só o delta `55392f8f..4e08ca8a` (`forge-check parecer delta`: `bin/forge-check`, o fragmento, as specs `-2` e `-3` e `tests/test_conferencia_dois_pedidos.py`), com o `bin/forge-check` da cópia (I-212: o vigente 0.48.8 ainda tem o defeito).

## A1 da rodada 1: fechado
`arquivos_do_brief` lê só a linha `- arquivos:` do Entregar; sem ela, nenhum item ancora. `test_brief_do_portao_sem_arquivos_nao_ancora_o_codigo_citado` (S1) e `test_brief_do_portao_sem_arquivos_nao_ancora_o_anexo_citado` cobrem a fronteira, e o mutante EA-M12 (a linha trocada por qualquer item de lista) morre.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief do portão sem `arquivos:` não ancora o código citado (S1) | `AnexoDoBriefDoPortao.test_brief_do_portao_sem_arquivos_nao_ancora_o_codigo_citado` | linha `arquivos:` ausente | passou; falha no 55392f8f |
| Sem `arquivos:`, nem o anexo citado no Entregar vale | `...test_brief_do_portao_sem_arquivos_nao_ancora_o_anexo_citado` | linha `arquivos:` ausente | passou (guarda; EA-M12 a prova) |
| Oráculo declarado, mudado pelo autor, segue fora (S2); controle sem brief (S3) | `...test_oraculo_declarado_pelo_portao_mudado_pelo_autor_segue_fora`, `...test_oraculo_sem_brief_do_portao_segue_fora` | fora da subpasta do tipo | passou; S2 falha no 55392f8f, S3 é o controle |
| Oráculo gravado junto do parecer segue fora (A2) | `...test_oraculo_gravado_junto_do_parecer_segue_fora` | subpasta da pasta do tipo | passou; falha no 55392f8f |
| Anexo mudado sem o parecer segue fora (S4, A3) | `...test_anexo_mudado_sem_o_parecer_segue_fora` | commit sem parecer na raiz | passou; falha no 55392f8f |
| Item `pasta/` da linha `arquivos:` cobre o anexo | `...test_pasta_na_linha_de_arquivos_cobre_o_anexo` | glob de pasta | passou (EA-M13 a prova) |
| Regressão: anexo declarado, commit misto, papel, pedido, aceite, git que falha | os testes da rodada 1 de `AnexoDoBriefDoPortao` (realinhados) | papel, pedido, aceite, falha fechada | passou |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 55392f8f888bbee88269a40ebc8c1b574340f593 --modulos test_conferencia_dois_pedidos`:

```
vermelho: base=55392f8f888b head=4e08ca8ab0c3 módulos=test_conferencia_dois_pedidos (restrito por --modulos)
test_anexo_mudado_sem_o_parecer_segue_fora · H=ok · B=falha · prova (asserção)
test_brief_do_portao_sem_arquivos_nao_ancora_o_codigo_citado · H=ok · B=falha · prova (asserção)
test_oraculo_declarado_pelo_portao_mudado_pelo_autor_segue_fora · H=ok · B=falha · prova (asserção)
test_oraculo_gravado_junto_do_parecer_segue_fora · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=103; prova (asserção)=4
```

As sondas S1, S2, S4 e o A2 falham no 55392f8f e passam no 4e08ca8a. S3 (controle) e os demais passam nos dois lados, como esperado.

## Mutantes (um por vez, à mão, `FORGE_SUITE_PROCS=1`, `--base 55392f8f`)
- `--cobertura --base 55392f8f`: nenhuma linha de guarda do delta sem mutante (3841, 3855, 3870, 3877, 3883, 3891, 3892 cobertas).
- `bin/forge-mutante tests/mutantes/v049-entrega-escopo-lote-2.json --base 55392f8f888bbee88269a40ebc8c1b574340f593`: `base=55392f8f888bbee88269a40ebc8c1b574340f593 mb=55392f8f888bbee88269a40ebc8c1b574340f593 rev=4e08ca8ab0c3e4816748d403d0e7ef39fcfa48d4`; EA-M1 a EA-M8 morreram (bin/forge-check:3839, 3841, 3855, 3856, 3857, 3858, 3892, 12035).
- `bin/forge-mutante tests/mutantes/v049-entrega-escopo-lote-3.json --base 55392f8f888bbee88269a40ebc8c1b574340f593`: EA-M9 a EA-M14 morreram (3842, 3865, 3870, 3877, 3883, 3891). Nenhum sobrevivente.

## Parecer
Aprovado no delta: o A1 está fechado, os quatro testes das sondas S1, S2, S4 e do A2 provam a correção (vermelho no 55392f8f, verde no 4e08ca8a), EA-M10 a EA-M14 e os realinhados morreram, e o CI do `4e08ca8a` está verde. O parecer anterior (reprovado) fica superado por este.
