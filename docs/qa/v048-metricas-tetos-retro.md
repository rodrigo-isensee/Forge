---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: c74e3505ccfa2ff6800b39a8c9b41b2ba5071fb9
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 forge ritmo tetos (MEDIDA-TETOS-RETRO, E14.431, 1ª rodada, E14.485)

`forge ritmo tetos --desde <ref>` só lê: lista cada teto de `limite_linhas` (tests/config.json) e do núcleo e dos agentes (docs/regras/orcamento.json) que subiu ou sumiu, com commit e assunto; sai 1 se subiu sem `afrouxa-regra` no assunto, 2 em uso ou ref inválida. Teto novo ou que desceu não conta; o alvo é ignorado; JSON ilegível ou valor não inteiro não derruba. Linha na retrospectiva da skill `kanban-metricas`. Sem especificação de UX: as obrigações são as do brief.

- ci: 7290aaec0155e828abd5c573fa317b3e22c32f35 verde

CI do run 46291891439 (head 7290aaec): concluído com sucesso, incluindo as 5 partes da suíte, bateria (python 3.14), instalação e teto de pulados. O envio do parecer do review (37588b37) só adiciona docs/reviews/.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teto que sobe sem motivo sai 1 com commit e assunto | Tetos.test_limite_que_sobe_sem_motivo_sai_1_com_o_commit | subida de 110 para 120 | passou |
| `afrouxa-regra` no assunto (sem distinguir caixa) dá rc 0 | Tetos.test_limite_que_sobe_com_afrouxa_regra_no_assunto_sai_0 | marca com caixa alterada | passou |
| Teto que desce ou nasce não conta | Tetos.test_teto_que_desce_ou_nasce_nao_conta | descida e teto novo | passou |
| Teto removido conta | Tetos.test_limite_removido_conta_como_afrouxado | chave sumida | passou |
| Orçamento: núcleo e agente contam, alvo não | Tetos.test_orcamento_conta_teto_do_agente_e_do_nucleo_e_ignora_o_alvo | alvo subindo sozinho | passou |
| Subida anterior ao `--desde` fica fora | Tetos.test_subida_antes_do_desde_fica_fora | limite do intervalo | passou |
| JSON ilegível, bool e string não derrubam | Tetos.test_json_ilegivel_ou_valor_nao_inteiro_nao_derruba | `{`, `[]`, True, "200" | passou |
| Ref inválida sai 2 | Tetos.test_ref_invalida_sai_2 | ref inexistente | passou |
| Uso errado sai 2 | Tetos.test_uso_errado_sai_2 | sem args, sem valor, flag errada, valor `--help`, argumento extra | passou |
| Linha na retrospectiva | test_metricas_texto (2 testes) | n/a | passou |

## Cenários e resultado real
- Testes novos na base: `bin/forge-testes --vermelho 1e2ac34505f7679905c3bcd92c5c69095bc10f79 --modulos test_ritmo` deu `vermelho: base=1e2ac34505f7 head=7290aaec0155 módulos=test_ritmo`, os 9 testes de `Tetos` com `H=ok · B=falha · prova (asserção)`; os 14 antigos "não prova (passa na base)", como esperado.
- Local: `test_ritmo` 23 testes OK; `test_testes_tocados` 203 OK (skipped=1, já existente); `test_metricas_texto` 2 OK.
- Mutação: `bin/forge-mutante --cobertura --base 1e2ac34505f7` lista só linhas `coberta`, nenhuma `não coberto`. `bin/forge-mutante tests/mutantes/v048-metricas-tetos-retro.json tests/mutantes/v048-metricas-tetos-retro-2.json` (em série) rc=0: M1 a M15 `morreu` (linhas 99, 101, 77, 70, 79, 85, 95, 95, 109, 116, 129, 84, 112, 113, 111), nenhum sobrevivente nem equivalente.
- Bugs: nenhum.

## Volta 1 (delta até 51ad562d, E14.529)

`forge-check parecer delta` (intervalo 7290aaec..51ad562d) lista no domínio: `bin/forge-ritmo`, `tests/test_ritmo.py`, `tests/mutantes/v048-metricas-tetos-retro-3.json`, `skills/kanban-metricas/SKILL.md`, `changelog.d/`. Reteste só disso.

- ci: 51ad562de7039eb10e24dad0e06fe9fd23efe658 verde

`gh pr checks` do PR 1027: runs 46297806918 e 46297806884 com headSha 51ad562d, concluídos com sucesso (5 partes da suíte, python 3.14, instalação, teto de pulados, catraca); `bateria (pareceres)` e `bateria (espera parecer)` também passam.

| Critério (delta) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: rodado de subpasta acha o teto que subiu (`:/caminho`) | Tetos.test_rodado_de_subpasta_acha_o_teto_que_subiu | cwd fora da raiz | passou; M16 morre |
| A2: `afrouxa-regra` no corpo do merge que trouxe o commit é motivo | Tetos.test_afrouxa_regra_no_corpo_do_merge_que_trouxe_o_commit_e_motivo | motivo só no corpo do merge | passou; M19 morre |
| A2: merge sem a marca segue sem motivo | Tetos.test_merge_sem_afrouxa_regra_segue_sem_motivo | merge sem marca | passou; M18 morre via test_limite_que_sobe_sem_motivo_sai_1_com_o_commit |
| A2: merge posterior não dá motivo a commit já na linha principal | Tetos.test_merge_posterior_nao_da_motivo_a_commit_da_linha_principal | commit anterior ao merge | passou; M17 morre |
| A3: linha curta na skill | test_metricas_texto (2 testes) | n/a | passou |

- Vermelho: `bin/forge-testes --vermelho 1e2ac34505f7679905c3bcd92c5c69095bc10f79 --modulos test_ritmo` deu `vermelho: base=1e2ac34505f7 head=51ad562de703 módulos=test_ritmo`; os testes de `Tetos`, incluindo os 4 novos (subpasta, corpo do merge, merge sem marca, merge posterior), saem `H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=14; prova (asserção)=13`.
- Local: `python3 -m unittest tests.test_ritmo tests.test_metricas_texto` 29 testes OK.
- Mutação: `bin/forge-mutante --processos 2` nas 3 specs (M1 a M19): todos `morreu` (M16 linha 114, M17 e M18 linha 102, M19 linha 118), nenhum sobrevivente nem equivalente. `bin/forge-mutante --cobertura --base 7290aaec0155` lista `coberta` nas linhas 102 (M17, M18) e 118 (M19), nenhum `não coberto`; `base=7290aaec0155 mb=7290aaec0155 rev=51ad562de7039eb10e24dad0e06fe9fd23efe658`.
- Bugs: nenhum.

## Volta 2 (delta até c74e3505, E14.542)

`forge-check parecer delta` (intervalo 51ad562d..c74e3505) lista no domínio: `bin/forge-ritmo`, `tests/test_ritmo.py`, `tests/mutantes/v048-metricas-tetos-retro-3.json`. Reteste só disso: `mensagem_do_merge` percorre `rev-list --first-parent --merges --reverse sha..HEAD`, usa o primeiro merge M com `merge-base --is-ancestor sha M` = 0 e mantém a recusa por `M^1`.

- ci: c74e3505ccfa2ff6800b39a8c9b41b2ba5071fb9 verde

`gh pr checks` do PR 1027: runs 46302375853 e 46302375858 com headSha c74e3505, concluídos com sucesso (5 partes da suíte, python 3.14, instalação, teto de pulados, catraca, bateria pareceres e espera parecer).

| Critério (delta) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Commit depois do que sobe o teto ainda acha o merge | Tetos.test_commit_depois_do_que_sobe_o_teto_ainda_acha_o_merge | commit posterior ao teto no ramo | passou; falha na base |
| Ramo que mesclou a develop ainda acha o merge | Tetos.test_ramo_que_mesclou_a_develop_ainda_acha_o_merge | merge da develop dentro do ramo | passou; falha na base |
| Merge alheio anterior não dá motivo ao commit do ramo | Tetos.test_merge_alheio_anterior_nao_da_motivo_ao_commit_do_ramo | merge anterior sem relação | passou; falha na base |
| M17 e M18 refeitos na spec -3 | M17 linha 104, M18 linha 102 | recusa por `M^1`, merge sem marca | morrem |

- Vermelho: `bin/forge-testes --vermelho 1e2ac34505f7679905c3bcd92c5c69095bc10f79 --modulos test_ritmo` deu os 3 testes novos de `Tetos` com `H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=14; prova (asserção)=16`.
- Local: `python3 -m unittest tests.test_ritmo tests.test_metricas_texto` 32 testes OK.
- Mutação: `bin/forge-mutante --processos 2 --base 51ad562de7039eb10e24dad0e06fe9fd23efe658 tests/mutantes/v048-metricas-tetos-retro-3.json` rc=0, `base=51ad562de703`: M16 (linha 117), M17 (104), M18 (102), M19 (121) `morreu`. `--cobertura --base 51ad562d` lista M17 e M18 como `coberta`, nenhum `não coberto`.
- Bugs: nenhum.
