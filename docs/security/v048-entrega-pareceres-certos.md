---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: 82b2f3e848888f627e3f5d1f032ee0f0e2146160
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1099, E14.1209, volta 3)

Delta lido (`forge-check parecer delta`): `c41ea54f..82b2f3e8`. No domínio, só o `bin/forge-check`: `reprovados_escondidos` (3545), `supera_o_reprovado` (3514), `versoes_que_citam` (3536), `ultimo_registro` (3507), o uso na entrega (3879) e no `pr` (2284, 2287), a autoria no não exigido (2495) e a do `anexo_implicito` (3389). Fora do domínio, li só os testes dos caminhos em `tests/test_conferencia_dois_pedidos.py` e rodei as classes `ReprovadoEscondido` e `ReprovadoNaBase` neste head: 48 testes, OK.

- ci: 82b2f3e848888f627e3f5d1f032ee0f0e2146160 verde

(`gh pr checks 1099`: runs 46747517870 (CI) e 46747517459 (Catraca) neste head, todos os jobs `pass`. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono.)

Gatilhos: controle da fábrica (bin/forge-check, conferência de entrega e `pr`), docs/regras/R-SEGURANCA.md

## Conferência dos caminhos (docs/security/v048-entrega-pareceres-certos-caminhos.md)
| Caminho | Fechado | Teste (tests/test_conferencia_dois_pedidos.py) |
|---|---|---|
| C1 âncora sem histórico | sim (3879, antes do laço) | `test_c1_s7_*` (526), `test_c1_s8_*` (533), `test_c1_s5_review_regravado_pelo_autor_sem_m2` (540) |
| C2 mandado pelo portão | sim (`aceitos` com `etapas_dos_briefs_da_branch`) | `test_c2_s12_*` (559), `test_c2_s12b_*` (562) |
| C3 mesclado na volta | sim | `test_c3_s14_mesclado_na_volta` (566) |
| C4 trazido por merge | sim (3389: com registro decide a autoria; o escondido pega o S13) | `test_c4_s13_*` (584), `test_c4_s4_com_pedido_igual_ao_slug_segue_fora` (591) |
| C5 diff líquido | sim (história da pasta, fora da lista do diff) | `test_c5_s9_*` (600, entrega e `pr` com e sem ref), `test_c5_checkout_da_versao_anterior_ao_intervalo` (990) |
| C6 nome que o `pr` não lê | sim (superado só no nome que o `documentos` lê) | `test_c6_s10_*` (617), `test_c6_s10b_*` (620), `test_c6_s10c_*` (623), `test_superado_so_num_nome_que_o_pr_le` |
| C7 replay com autoria antiga | sim (`commit:` descendente, registro posterior e texto ausente da história até o reprovado, 3514-3533) | `test_c7_s11_replay_sem_m2` (640), `test_c7_s11_replay_com_m2` (643), `test_c7_replay_do_aprovado_antigo_no_mesmo_commit` (731), `test_c7_replay_de_aprovado_de_ramo_lateral` (743) |
| C8 `pr` do não exigido | sim (2495 autoria; 2284 escondido de todo tipo, `vistos={pedido}`) | `test_c8_s15_aprovado_forjado_sem_autoria_no_pr` (647), `test_c8_reprovado_do_par_release_no_head_reprova_o_pr_do_codigo` (653) |
| C9 reprovado no Base-sha | sim (o `git grep` lê a árvore do Base-sha) | `test_c9_reprovado_no_base_sha_regravado_como_aprovado` (971), `test_c9_veredito_trocado_pega_o_reprovado_no_base_sha` (977, EPC-M15 realinhado) |
| C10 CI sem autoria | não, por decisão do dono (cartão, fora desta volta) | nenhum, como previsto; `test_sem_registro_de_autoria_o_descendente_supera` fixa o limite |
| D1 replay sobre reprovado sem registro | sim (texto do head ausente da história até o reprovado, 3530-3533) | `test_d1_replay_do_aprovado_sobre_reprovado_sem_registro` (680) |
| D2 reprovado com `contrato: 0` | sim (à vista só o que o `validar_documento` aceita, 3564) | `test_d2a_*` (665), `test_d2b_*` (672) |

Corpus de legítimos do "Conserto único": todos com teste e verdes (volta normal, regravado pelo revisor, troca por reprovado novo, AQ-5 no mesmo commit, outra branch ou pedido fora, branch com prefixo, sem frontmatter, git que falha em `rev-list`, `grep`, `show`, `merge-base`, `log` e `rev-parse`).

## Estado dos achados anteriores
- A3 (volta 2): corrigido; é o C1, provado por `test_c1_s7_*` e `test_c1_s8_*`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O C10 segue como cartão de arquitetura para o dono (`R-DECISAO`): no CI sem `.forge/run/autoria.jsonl`, o aprovado forjado com `commit:` novo e texto novo supera o reprovado; o hook `parecer` local, com o registro, o barra. Ferramentas: leitura estática e sondas locais. Duas sondas extras, em subclasse temporária de `ReprovadoEscondido` já apagada, deram fora na entrega e violação no `pr`: o reprovado movido para fora da pasta (`docs/outro/x.md`) e para `docs/devops/x.txt`. Nenhuma varredura de terceiros se aplica a este diff.
