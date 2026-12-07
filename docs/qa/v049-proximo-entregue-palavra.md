---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-proximo-entregue-palavra
commit: 3a4c060ee1fe6d133afeb5e146b0e36677faf479
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 · PR 1302 (E1.888), `forge-check proximo` só fecha a etapa pela regra de `etapa_entregue_na_linha`

- ci: 3a4c060ee1fe6d133afeb5e146b0e36677faf479 verde

Código testado: `3a4c060e` (cópia própria do head remoto). Diff contra a base `8ab7c6e9`: `bin/forge-check` (`etapas_do_proximo`), `tests/test_proximo.py`, `tests/mutantes/v049-proximo-entregue-palavra.json`, `tests/mutantes/v0432-integracao-2.json`, fragmento de changelog. Rodei só os módulos que o diff toca, um por vez, `FORGE_SUITE_PROCS=1`; a suíte inteira é do CI.

## Achados

## Critério → teste → resultado
| Critério (E1.888 / pedido) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Negação, futuro e pergunta não fecham ("não entregue", "a ser entregue", "entregue? não") | `ProximoEntreguePelaRegra.test_negacao_futuro_e_pergunta_nao_fecham_a_etapa` | palavra solta com o id na linha | passou; cai na base |
| Id logo antes de `entregue` (com papel entre parênteses) segue fechando | `test_id_logo_antes_de_entregue_segue_fechando` | não regredir o caso feliz | passou; passa na base (guarda de regressão, esperado) |
| Só a 1ª etapa antes de `;` fecha | `test_so_a_primeira_etapa_antes_do_ponto_e_virgula_fecha` | segunda etapa fica "em curso" | passou; cai na base |
| Linha de parecer (`.md=`) não entrega | `test_linha_de_parecer_nao_entrega` | parecer não é entrega | passou; cai na base |
| Dois ids na linha ("E1.1 e E1.2 entregues", "E1.1, E1.2 entregues") não fecham nenhuma | `test_dois_ids_com_entregues_no_fim_nao_fecham_nenhuma` | lista de ids | passou; cai na base |
| Entrega conferida e branch mesclada seguem fechando | `Proximo.test_entrega_conferida_do_brief_selado_entrega_a_etapa_do_cobre`, `ProximoBranchMesclada` | os dois outros caminhos de `entregue` | passou |
| Fixture de `test_todas_entregues_nao_vira_pedido_sem_etapas` com uma linha por etapa | `ProximoPorEtapa.test_todas_entregues_nao_vira_pedido_sem_etapas` | 3 etapas entregues | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 8ab7c6e9 --modulos tests.test_proximo`: `contagem: não prova (passa na base)=34; prova (asserção)=4`. Os 4 que provam são os de negação/futuro, `;`, parecer e dois ids; o de `id logo antes de entregue` passa na base por desenho (guarda de regressão).
- Módulos tocados no head, cada um sozinho: `tests.test_proximo` 38 OK; `tests.test_classe_risco` 33 OK; `tests.test_etapa_do_brief` 89 OK; `tests.test_volta_por_delta` 117 OK; `tests.test_entrega_git_falha` 24 OK; `tests.test_reval_delta` 10 OK; `tests.test_forge` 679 OK (todos na cópia clonada).
- Mutante declarado do pedido: `bin/forge-mutante tests/mutantes/v049-proximo-entregue-palavra.json` → `morreu · bin/forge-check:9368` (rc 0). A lista cobre a única condição mudada do diff.
- Mutante realinhado de `tests/mutantes/v0432-integracao-2.json`: `forge-mutante ... --ids <o da guarda realinhada>` deu `controle vermelho` (mutante da guarda do `etapas_do_proximo`) (rc 2) tanto com prazo padrão quanto com `--prazo 900`. Causa: o controle roda os 7 módulos numa cópia sem `.git`; nela `tests.test_forge` cai em 6 testes sem relação com o diff (`ConferirBrief.test_pq_fraco_...`, `SandboxDoBash` x2, `PesosDaSuite.test_pr_nao_aumenta_...`, `ValidarPluginAviso` x2), enquanto os mesmos 679 passam na cópia clonada e no CI. Ou seja, é limite do ambiente da cópia, não do mutante. Prova à mão: apliquei o `de`→`para` do mutante realinhado (âncora achada uma vez na linha mudada) e `tests.test_proximo` caiu em 10+ testes (`test_etapa_entregue_branch_e_ultimo_veredito_aprovado`, `test_sem_registro_tudo_sai_nao_verificavel`, `ProximoBranchMesclada...`, `ProximoEntreguePelaRegra...`). Esse mutante morre; a prova oficial do spec fica para o CI.
- Decisão pedida: linha com dois ids ("E1.1 e E1.2 entregues") passa a não fechar nenhuma. É aceitável. Só `ids[0]` é candidato e o trecho até o 2º id (`, ` ou ` e `) não casa `entregue`, então a falha é sempre para o lado seguro: a etapa volta a "não verificável" e o `proximo` a oferece de novo, nunca fecha etapa que não foi entregue. Não esconde etapa entregue de forma permanente: a entrega conferida, a branch mesclada e a linha de um id por etapa a fecham. É a mesma regra do arquivamento (`etapas_fechadas`), então `proximo` e arquivo não divergem. Custo: quem escreve lista de ids numa linha tem que dividir; a fixture já foi ajustada.
- CI do head `3a4c060e` (`gh pr checks 1302`): todos verdes (suíte 1 a 10/10, instalação, pareceres, passos, verificações longas, teto de pulados, `catraca (conferência)`); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo do dono; o check `catraca` vermelho de 3 s é o que espera o rótulo, fora do que a G3 pede.
- `bin/forge-check` é arquivo de controle: a catraca espera o rótulo do dono; não é bloqueio do QA.
