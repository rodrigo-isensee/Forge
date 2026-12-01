---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-decisao-busca
commit: f25e5ff7109fb94c911cd7427bb273c6e06a3514
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 busca nas decisões antes de perguntar (E14.995)

## Achados
- A1 (recomendado) bin/forge_dono.py:735 · os ramos `except OSError` do KANBAN.md e `except (OSError, ImportError)` das ordens (aviso de busca parcial) não têm teste nem mutante; só o pedido vizinho ilegível (r.md) é provado. Comportamento conferido à mão: avisa, não bloqueia.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| mesma ref e tipo bloqueia, sem gravar | test_mesma_ref_mesmo_tipo_bloqueia, test_pr_escrito_por_extenso_casa, test_cartao_do_quadro_e_ref, test_etapa_com_ponto_e_ref | rc 2 e sha do arquivo igual | passou (vermelho na base) |
| a vigente é a última; citar a decisão libera | test_decisao_vigente_e_a_ultima, test_citar_a_decisao_passa | outro dia não cita | passou |
| tipo diferente, ref diferente, sem hora, sem tipo, cartão fora do quadro: não bloqueia | test_tipo_diferente_passa, test_ref_diferente_passa, test_decisao_sem_hora_nao_bloqueia, test_sem_tipo_nunca_bloqueia, test_cartao_fora_do_quadro_e_id_de_regra_nao_sao_ref | excesso de bloqueio | passou (guardas de não-bloqueio, passam na base por desenho; os mutantes as exercitam) |
| parecido, aberta, outro pedido, ordem: só avisa | test_termos_so_avisam, test_pergunta_aberta_repetida_so_avisa, test_outro_pedido_so_avisa, test_ordem_em_vigor_so_avisa | limite de 3 termos | passou (vermelho na base) |
| arquivo ilegível vira aviso, não bloqueio | test_ilegivel_so_avisa_busca_parcial | bytes inválidos em pedido vizinho | passou; KANBAN e ordens só à mão (A1) |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho e5a9d87f… --modulos test_forge_dono`, saída 0, `base=e5a9d87f7cdb head=f25e5ff7109f`: 10 provam por asserção e 1 por API ausente; 7 negativos passam na base (esperado). Módulo no head: 111 testes, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-decisao-busca.json …-2.json …-3.json --processos 4`: M1 a M23 todos `morreu`, nenhum sobrevivente. `--cobertura --base e5a9d87f…`: toda condição mudada coberta ou isenta com justificativa.
- Ilegível à mão: `_ler_com_teto` com OSError no KANBAN devolve `(None, ['anotar: aviso: KANBAN.md ilegível; busca parcial'])`; `_ordens` com ImportError devolve o aviso de ordens; ambos sem bloqueio.

- ci: f25e5ff7109fb94c911cd7427bb273c6e06a3514 verde
