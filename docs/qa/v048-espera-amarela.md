---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: 0567d10f30a5618e521bff5e313b927ad75f13b8
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-espera-amarela (E14.672, volta 4, de 3eba0ce4 a 0567d10f)

- ci: 0567d10f30a5618e521bff5e313b927ad75f13b8 verde

CI do PR 1041 no head 0567d10f (run CI 46340139227 e run Espera 46340139140, ambos `completed success`): suíte 1 a 5 de 5, teto de pulados, instalação, bateria (passos, pareceres, verificações longas, python 3.14), catraca (conferência) e espera em andamento (CI e Catraca), todos success. A branch avançou depois só com pareceres (docs/devops, docs/reviews, docs/security); os runs do head novo seguiam pendentes na leitura.

Volta 3: o único achado (A1, recomendado) não bloqueava e segue como cartão. Delta da volta 4: `espera.yml` ganha `labeled`, `unlabeled`, `edited`, o filtro `created_at >= DESDE` e a saída da perna CI nesses eventos; teste novo `test_rotulo_e_edicao_so_esperam_...`; mutantes em 3 specs (20). Os 20 mutantes morrem, mas o desenho tem uma interação não coberta por teste (A2).

## Achados
- A1 (recomendado) bin/forge-mutante:890 · `--cobertura` marca todo arquivo não Python (YAML de workflow) como `não coberto`, mesmo com mutantes mortos; vira ruído. Cartão: reconhecer a spec que mira o arquivo ou avisar que o limite é do desenho.
- A2 (bloqueante) .github/workflows/espera.yml:19 · `labeled`/`edited` caem no grupo `espera-<PR>` com cancel-in-progress e cancelam o run que espera o CI; a perna CI do novo sai em :57 sem gravar, e o amarelo `bateria (espera parecer)` some ou nunca fecha. Sem teste. Bug: docs/qa/bugs/v048-espera-cancela-perna-ci.md

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Espera grava `pending` no contexto de espera, com run em andamento ou já verde | `EsperaRoda.test_espera_grava_pending_...` | contexto nunca o exato | passou |
| Fim da espera grava `success` só sobre `pending` antigo com o agregador exato verde | `test_fim_da_espera_so_vira_success_...` | sem pending antigo; exato ausente | passou |
| Run não verde ou fluxo desconhecido não mexe no sinal | `test_run_que_terminou_sem_ser_verde_...` | 5 conclusões | passou |
| Sem run ou run sem espera: polling, e no teto não grava | `test_run_ainda_sem_espera_...` | vazio; teto 0 e folgado | passou |
| API sem ler runs, jobs ou status: vermelho, sem gravar | `test_api_que_nao_le_...` | falha fechada | passou |
| Consulta pega o head e só jobs verdes do run | `test_a_consulta_pega_os_runs_...` | head exato | passou |
| Rótulo, retirada e edição esperam só o run de Catraca nascido do evento; o CI não espera | `test_rotulo_e_edicao_so_esperam_...` (3 ações x 2 fluxos mais synchronize) | `created_at >= DESDE`; CI sem espera | passou |
| Rótulo durante a espera do CI em curso não a derruba | nenhum | grupo `espera-<PR>` | sem teste (A2) |
| Fixação 1 a 9 (permissões, sem checkout, env, contexto, estado, sha, só PR do repo, timeout, ci/catraca sem escrita) | `FixacaoDoWorkflowDeEspera.test_1` a `test_9` (o 7 com os tipos novos) | fork e Dependabot; sem `workflow_run` | passou |

## Cenários e resultado real (volta 4)
- `python3 -m unittest tests.test_espera_amarela`: 16 testes, OK. `tests.test_textos_ci_custo` e `tests.test_afetados_catraca_custo`: 27 testes, OK.
- `tests/catraca.py`: recusa com R-CONFORMIDADE (workflow mudado, falta o rótulo `afrouxa-regra` do dono depois do último push). Esperado: decisão do dono, não falha de teste.
- Mutantes, `bin/forge-mutante` das 3 specs com `--processos 4`: E1 a E20 todos `morreu` (conferidos contra o diff: E17 `types`, E18 filtro de data, E19 saída da perna CI, E20 lista de ações).
- Vermelho: E17 a E20 mortos provam que o teste novo cai sem a implementação. O `--vermelho` contra a base de integração dá sem veredito, como na volta 3 (o `espera.yml` não existe lá).
- Limite documentado e aceito: o check run `catraca (espera rótulo)` segue verde ao lado do status amarelo (A4 do review, recomendado).
