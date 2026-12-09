---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-item-recusa-nenhum
commit: 3e8610437f4c4b96fb8307a868f42b1ac0bd53e1
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 CI-ITEM-ACEITA-NENHUM-NO-PARECER (E1.1214)

- ci: 3e8610437f4c4b96fb8307a868f42b1ac0bd53e1 verde

Diff lido: 9e5c478d..3e861043 (uma linha em `cmd_pr`: `validar_documento(rel, texto, estrito=de_trabalho)`, o teste novo, a fixture `REVIEW`, o mapa em `bin/forge-testes`, a spec de mutantes, o fragmento).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| "- Nenhum." no parecer da branch reprova no PR | `test_nenhum_no_parecer_da_branch_reprova` | linha fora do formato no bloco (R-QA) | passou; vermelho na base |
| Bloco no formato passa (sem falso positivo) | `test_bloco_vazio_ou_com_achado_no_formato_passa` | achado válido | passou (controle, passa na base) |
| Promoção (sem branch de trabalho) segue sem o estrito | `test_sem_branch_de_trabalho_segue_o_modo_de_hoje` | `branch` em `BASES_DO_FLUXO`: parecer legado não reprova | passou (guarda de regressão, passa na base) |

## Cenários e resultado real
- Promoção: `de_trabalho = bool(branch) and branch not in BASES_DO_FLUXO` (linha 2285); com `develop` o estrito fica falso e o parecer antigo com "- Nenhum." não reprova. Coberto pelo 3º teste.
- Fixture `REVIEW` em `tests/test_forge_check_pr.py`: a prova `- ci:` sai de dentro de `## Achados` para `## Parecer`. A mudança só afasta a linha do bloco (sob o estrito ela seria "fora do formato"); frontmatter, texto e asserções ficam iguais, e a suíte do PR passou: não esconde caso.
- Custo do corpus dos hooks: o diff troca um argumento, sem segunda validação nem laço novo; `bateria (passos)` e `bateria (verificações longas)` verdes no head. Não medi os passos à mão (carga acima do teto).
- Vermelho (`bin/forge-testes --vermelho 9e5c478d244085478d5203413ce9d76da62eee1d --modulos test_ci_item_recusa_nenhum`):
  `vermelho: base=9e5c478d2440 head=3e8610437f4c módulos=test_ci_item_recusa_nenhum (restrito por --modulos)`
  `test_nenhum_no_parecer_da_branch_reprova · H=ok · B=falha · prova (asserção)`
  `contagem: não prova (passa na base)=2; prova (asserção)=1`
- Mutantes: `bin/forge-mutante tests/mutantes/v049-ci-item-recusa-nenhum.json` recusou pela carga: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Pela decisão do time (09/12, 11:11), apoio-me no log do autor e leio cada mutante contra o teste que o mata, sem rodar à mão:
  - M1 (`estrito=False`): o "- Nenhum." deixa de gerar a linha; `test_nenhum_no_parecer_da_branch_reprova` espera 1 e obtém 0: morre.
  - M2 (`estrito=True`): na promoção (`develop`) o "- Nenhum." passa a gerar a linha; `test_sem_branch_de_trabalho_segue_o_modo_de_hoje` espera `[]`: morre.
  - Há uma só linha de guarda mudada no diff e os dois mutantes a cobrem nos dois sentidos; nenhuma guarda sem mutante.
- Janela de carga: `cpu.pressure` ausente neste cgroup; `cpu.stat` no fim (usage_usec 56755402410, nr_throttled 90131 de 222663 períodos); carga já acima do teto no início. Não houve teste de velocidade nem E2E; o veredito não depende dela.
- Pendentes no PR (esperam este parecer e o rótulo do dono): `bateria (espera parecer)` e `catraca (espera rótulo)`; o resto verde.
