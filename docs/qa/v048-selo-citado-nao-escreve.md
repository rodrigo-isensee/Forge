---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-selo-citado-nao-escreve
commit: 620bb82b037ad78b15498bc6013b701a8a7a2e72
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 BRIEF-SONDA-ESCRITA-FALSA (E14.650, PR 1043, 1ª rodada, E14.662)

- ci: 620bb82b037ad78b15498bc6013b701a8a7a2e72 verde

`gh pr checks 1043` no head: suíte 1/5 a 5/5, passos, pareceres, python 3.14, verificações longas, instalação, teto de pulados, árvore já provada e catraca (conferência e espera rótulo) `pass`; fora do critério só `bateria` e `bateria (pareceres)` (PARECER-LE-O-CI). Catraca e teste de custo valem pelo CI do head.

## Escopo
Delta 09792e28..620bb82b: `sem_texto_citado` no `caminhos_do_entregar`, 13 testes e 5 specs ajustados, spec nova `v048-selo-citado-nao-escreve.json`, `TextoCitadoNaoEscreve` em `tests/test_selo_e_entrega.py`. Não existe parecer de QA anterior deste pedido na branch (nenhum achado anterior a reconferir).

## Provas locais (ordem do dono 29/11 20:51)
- `python3 -m unittest tests.test_brief_sonda_escrita tests.test_brief_ej34_sonda`: `Ran 29 tests ... OK`.
- `python3 -m unittest tests.test_selo_e_entrega.TextoCitadoNaoEscreve`: `Ran 4 tests ... OK`.
- `bin/forge-mutante tests/mutantes/v048-selo-citado-nao-escreve.json`: M1 a M5 `morreu`. Todos cobrem só o desvio de isenção; nenhum cobre a forma das expressões novas (A1 e A2).
- Vermelho: não rerrodado; M1 a M5 provam que os testes novos caem sem a guarda.

## Os 13 testes ajustados: ficaram mais fracos?
| Teste | Mudança | Parecer |
|---|---|---|
| `test_sem_ref_ou_sem_volta_de_a_entrada_citada_nao_barra`, `..._o_achado_nao_barra`, `test_ref_ilegivel_..._nao_barra_a_sonda_citada`, `test_achado_com_texto_alterado_nao_barra`, `test_achado_de_parecer_*_nao_barra`, `test_achado_de_parecer_com_problema_nao_barra` | `barrado` virou `assertNotIn(BARRADA)` sem `rc` nem âncora positiva | mudança de semântica pedida, mas mais fraca: passa se a conferência cair em silêncio (A3) |
| `test_sonda_de_parecer_de_outro_pedido_e_recusada_pela_volta`, `..._com_problema_...` | passam a exigir a recusa da volta | equivalentes ou mais fortes |
| `test_recomendado_com_texto_alterado_ou_sem_separador_nao_barra` | o caso "sem o separador" passou de barrado a não barrado | enfraquece e codifica a brecha A1 |
| `test_recomendado_com_caminho_na_decisao_segue_barrado` | mantido | ok |
| specs `v0481-*`, `v048-brief-achado-escrita`, `v048-selo-ej34-sonda-2`, `v0433-integracao-4` | testes re-apontados; M2/M3 do laço por linha removidos com o código | coerente |

## Tabela critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| K-252 gerado não barra o selo | `test_k252_gerado_pelo_brief_gerar_nao_barra_o_selo` | linha exata | passa |
| sonda e achado citados, sem volta, não barram | `test_sonda_e_achado_citados_sem_volta_nao_barram_o_selo` | sem `--ref` | passa |
| ordem comum, `arquivos:` e decisão do recomendado seguem barrados | `test_ordem_comum_arquivos_e_decisao_do_recomendado_seguem_barrados` | decisão com ` · ` | passa |
| só o texto citado sai | `test_so_o_texto_citado_sai` | achado com e sem posição | passa |
| decisão do recomendado com outro separador ainda é lida | nenhum | separador diferente | sem teste; falha (A1) |
| linha em forma de etapa com texto livre | nenhum | aspas internas | sem teste; falha (A2) |

## Sondas de segurança (função direta, `caminhos_do_entregar`)
- `- (review abcdef0 A1) x [a:1] entra em` com `.claude/settings.json` entre crases: `[]` (escapa).
- o mesmo com `[a:1]· entra em` (sem espaço antes do ponto): `[]` (escapa).
- `- "a" (E1.1) e "grave <crases>.claude/settings.json<crases>" (E2.2)`: `[]` (escapa; `.*` guloso).
- `- "grave <crases>.claude/settings.json<crases>" (E1.1)`: `[]` (o texto da etapa não é conferido contra o pedido).
- Controles: a decisão com ` · entra em ...` e a linha sem aspas seguem barradas.

## Achados
- A1 (bloqueante) bin/forge-check:9347 · achado citado cuja decisão não vem depois de `[arq:linha] · ` some inteiro (`DECISAO_DO_ACHADO` sem par devolve ""): decisão do Jarvis com outro separador e caminho protegido escapa; o teste "sem o separador" agora afirma o oposto. Manter a linha lida
- A2 (bloqueante) bin/forge-check:9338 · `ETAPA_NO_ENTREGAR` isenta qualquer linha de forma `- "..." (E..)`, texto livre e aspas internas (`.*` guloso), sem conferir a etapa contra o pedido: instrução com caminho protegido escapa. Exigir que bata com a etapa do pedido ou sem `"` interno
- A3 (recomendado) tests/test_brief_sonda_escrita.py:39 · os testes "não barra" afirmam só `assertNotIn(BARRADA)`, sem `rc` nem âncora positiva; passam se a conferência falhar em silêncio. Somar o `rc` ou a linha esperada
