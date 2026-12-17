---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-testes-catraca
commit: 36d92248d880faf63d85443a891d2d7aa6ec1be5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049 (PR 1569, E1.2627, testes da catraca por fixture)

Classe C, só testes. Head `36d92248`, base `f38d1d3f`, 1ª rodada. Nenhuma linha de código de produção mudada.

- ci: 36d92248d880faf63d85443a891d2d7aa6ec1be5 verde

## Escopo conferido
Diff `f38d1d3f..36d92248`: 5 arquivos, 134 linhas: `tests/test_catraca.py` (+1 teste em `TamanhoNoTextoDoPr`, classe nova `FiltrosSobreFixtures` com 4 testes), três fixtures em `tests/fixtures/catraca-filtros/` e o fragmento de changelog. Sem guarda mudada, logo sem spec de mutantes a conferir; a prova de que os testes pegam é a mutação à mão abaixo.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CATRACA-TESTE-FILTRO-POR-FIXTURE: rodada mais nova conta só a do mesmo PR e head | `test_rodada_mais_nova_conta_so_a_do_mesmo_pr_e_head` (jq tirado do `catraca.yml`, fixture de 7 rodadas) | cada conjunção do select (id, repositório, ramo, evento, head) isolada; zero rodadas novas | passou |
| Último check catraca do head decide | `test_ultimo_check_catraca_do_head` (4 casos) | sem check, só outro app, ordem fora da lista, verde velho e vermelho novo | passou |
| R1076-FILTRO-POR-NOME: FORA_DA_ENTREGA filtra pelo nome em qualquer workflow | `test_fora_da_entrega_filtra_por_nome_em_qualquer_workflow` | mesmo nome em outro workflow some; nome vizinho (`parecerX`) não; o merge segue barrando | passou |
| I-181 A2: pr-texto só com a base develop | `test_texto_do_pr_e_t1_so_com_a_base_develop` | um só passo; conjunção sem `||` | passou |
| I-181 A1: linha `teto: excedido` malformada barra o item de 151 linhas | `test_linha_teto_malformada_barra` (8 formas) | vírgula, espaço final, extenso, maiúscula, meio de linha, singular, marcador `+` | passou |

## Provas rodadas nesta cópia
- CI: `gh pr checks 1569` no head `36d92248`: as 10 partes da suíte, `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(verificações longas)`, `(suíte verde, falta parecer)`, `instalação`, `mutação (lista das specs)`, `mutação (specs do diff)`, `teto de pulados`, `árvore já provada na develop`, `catraca` e `catraca (conferência)`: todos `pass`. Só `bateria (espera parecer)` pendente (falta o parecer); os `skipping` são de push na develop.
- Afetados à mão: `python3 -m unittest tests.test_catraca.FiltrosSobreFixtures tests.test_catraca.TamanhoNoTextoDoPr`: `Ran 14 tests ... OK`.
- Mutação à mão (spec de 10 trocas aplicadas uma a uma e revertidas; árvore limpa depois), nos filtros do `catraca.yml`, no `FORA_DA_ENTREGA` de `bin/forge-check` e na regex de `bin/forge_tamanho.py`: `.id > $RUN_ID` virar `>=`; sem a conjunção de repositório; sem a de ramo; sem a de evento; `last` virar `first`; slug do app afrouxado; sem `github.base_ref == 'develop'`; sem `bateria (espera parecer)` no FORA_DA_ENTREGA; regex do teto com vírgulas opcionais; regex do teto sem a âncora de início de linha. Resultado: 10 de 10 morreram, nenhum sobrevivente.
- Vermelho antes do verde: não se aplica no sentido da base (sem mudança de código, os testes passam também sobre a base: são testes de caracterização); a prova de que podem falhar é a mutação acima.
- Janela de carga: rodada de poucos segundos de teste unitário, sem teste de velocidade nem E2E; sem E2E ou acessibilidade no escopo (sem interface).

## Cenários e resultado real
Sem defeito encontrado. Observação de método (não achado): os testes leem o `jq` do próprio `catraca.yml` por regex; mudar a forma das aspas do `--jq` quebra o teste com mensagem clara (`passo ... sem --jq`), não passa em silêncio.
