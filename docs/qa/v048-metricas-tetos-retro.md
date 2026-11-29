---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: 7290aaec0155e828abd5c573fa317b3e22c32f35
parecer: aprovado
escopo: completo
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
