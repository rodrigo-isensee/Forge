---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-espera-amarela (E1.93, PR 1166, head 7feffe03)

- ci: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a verde

`gh pr checks 1166` no head: suíte 1/10 a 10/10, teto de pulados, instalação, verificações longas, passos, pareceres, python 3.14, árvore já provada e catraca (conferência) em pass, e2e incluso; `bateria (suíte verde, falta parecer)` e `catraca (conferência verde, falta rótulo)` em pass (os exigidos `bateria` e `catraca` esperam o parecer e o rótulo, como o desenho manda). Nenhum check pendente ou vermelho fora esses.

## Cenários e resultado real
Diff lido: `ci.yml`, `catraca.yml` e `espera.yml` (nomes de espera trocados, gatilho do pending passa a ser o nome do job), docs, fragmento e testes. Sem especificação de UX; as obrigações são as do cartão (nome próprio do agregador em espera, exigidos intactos, janela de transição sem check exigido verde).
- `python3 -m unittest` em `tests.test_ci_workflow` (17), `tests.test_espera_amarela` (17), `tests.test_vigiar_ci` (24), `tests.test_ci_local` (78): todos OK, um módulo por vez.
- Vermelho: `bin/forge-testes --vermelho 8c39a5ea… --modulos test_ci_workflow`: `prova (asserção)=2` (inclui `test_o_pending_so_nasce_do_job_com_o_nome_que_o_agregador_recebe`); os outros 15 passam na base (guardas de regressão e testes antigos do módulo).
- Mutantes (carga 3,66, abaixo de 8): `bin/forge-mutante tests/mutantes/v049-espera-amarela.json`, rc=0: M1 a M7 `morreu` (ci.yml:675, catraca.yml:69, espera.yml:61, espera.yml:57, ci.yml:735, catraca.yml:92, ci.yml:474). Uma troca por linha de guarda mudada nos três workflows.
- Janela de transição (lida no diff e na doc): o gatilho `workflow_run` lê o `espera.yml` da `main` (padrão do repositório); até a release ele procura o nome antigo, o amarelo some e `bateria` e `catraca` seguem ausentes e barrando, nunca verdes. Está dito em `docs/protecao-de-branch.md` e no fragmento.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Agregador em espera nunca tem o nome do status pendente | `EsperaAmarelaSemNomeIgual.test_agregador_em_espera_nunca_tem_o_nome_do_status_pendente` | dois checks de mesmo nome | passa; M1 e M2 morrem |
| Pending nasce do job de nome próprio | `test_o_pending_so_nasce_do_job_com_o_nome_que_o_agregador_recebe` e `test_espera_amarela` | nomes divergentes (amarelo some) | passa; prova no vermelho; M3 e M4 morrem |
| Exigidos do ruleset com o nome de hoje | `test_exigidos_do_ruleset_seguem_com_o_nome_de_hoje` | check exigido ausente por renomeio | passa; M5 e M6 morrem |
| Nenhum job estático imita exigido ou status | `test_nenhum_job_estatico_imita_o_exigido_nem_o_status_pendente` | job estático com nome proibido | passa; M7 morre |

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:92 · na janela de transição o rollup não traz `bateria (espera parecer)` (o `espera.yml` da `main` não grava) e o vigia, que só reconhece esse nome, não encerra num PR que só espera o parecer. Passa a valer com a release. Vira cartão nas ideias.
