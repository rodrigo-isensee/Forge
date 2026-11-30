---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-develop-parte1-timeout
commit: 79fb653bee3a8ced23dd23680ffe4debc5af4b7a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 (E14.786, PR 1065, timeout da parte 1/5 da develop, classe T)

Revisão independente num clone próprio (`~/.forge-contrib/wt/v048-develop-parte1-timeout-qa-engineer`), head 46962bf7 (código do 79fb653b). Diff: `tests/test_testes_tocados.py` (+5), `tests/pesos-d4.json` (regerado), fragmento de changelog. Sem especificação de UX nem contrato de API (pedido de correção da suíte).

- ci: 79fb653bee3a8ced23dd23680ffe4debc5af4b7a verde

## Obrigação → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O cache de `textos_dos_testes` e `importados` não muda o que `MapaCobreImportacaoEVarredura` prova | a própria classe (3 testes) com mutante em `bin/forge-testes:442` (tira `*importam` do retorno de `modulos_do_teste`) | o fecho de importação vir do cache | classe passa (3 testes, 85 s); com o mutante: `FAILED (failures=154)`, ou seja, o teste segue pegando o defeito com o cache ativo |
| Os pesos novos não pulam nem perdem teste | `tests/test_pesos_teto.py` e `tests/test_pesos_do_ci.py` (31 testes, OK) mais a `completude_da_divisao` do `scripts/suite-partes.py` no CI | chave nova de classe ou teste dos módulos `test_catraca`, `test_forge`, `test_hooks` | 310 chaves antes, 366 depois, nenhuma removida; as 56 novas casam com módulo, classe ou teste existente; CI das 5 partes verde |
| Teto de 15 min e `test_pesos_teto` intactos | `tests/test_pesos_teto.py` | teto | sem diff em `.github/workflows/ci.yml` nem em `tests/test_pesos_teto.py`; 31 testes OK |
| Nenhum controle afrouxado | diff | n/a | só dados, 5 linhas de teste e changelog; nenhuma regra de guarda, nenhum hook, nenhum `skip` |

Vermelho antes do verde: não se aplica (nenhum teste novo de correção ou de regra; o diff mexe na velocidade de um teste e em pesos de divisão). Mutantes declarados: nenhuma linha de guarda mudada, nada a declarar; a sonda acima é do QA.

## Resultado do CI
`gh pr checks 1065` no head 46962bf7: todos os checks verdes (5 partes de suíte, e2e, instalação, teto de pulados, catraca), exceto `bateria (espera parecer)`, que espera os pareceres. No head, as partes passam em segundos por reaproveitar a árvore já provada (run do 79fb653b: 6m55s, 7m55s, 9m25s, 6m11s, 5m28s, todas abaixo de 15 min, conforme o review).
