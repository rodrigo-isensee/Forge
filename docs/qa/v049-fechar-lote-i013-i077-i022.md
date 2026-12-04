---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-lote-i013-i077-i022
commit: 4b8386690dae904c6931003e7adb31b7264bb7dc
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 · lote do forge-fechar (I-013, I-077, I-216, I-194), PR 1191

CI: pendente quando este parecer foi gravado (`gh pr checks 1191`: catraca (conferência), árvore já provada na develop, instalação (python 3.14) e bateria (passos) ainda em pending). Sem o check verde não gravo a linha `ci: <sha> verde`; o tech-lead confere antes do merge. O delta 22ae29f9..4cd001bb é só `docs/security/` (G3.7).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| I-013 2b: PR aberto com rótulo não recebe o merge da base (FECHAR-2B-SEM-ROTULO-PERDIDO) | `RotuloNo2b.test_rotulo_no_pr_aberto_para_o_2b_sem_enviar_o_merge` | com rótulo | passou |
| I-013 2b: sem rótulo, comportamento anterior | `RotuloNo2b.test_sem_o_rotulo_o_2b_traz_a_base_como_antes` | sem rótulo | passou (regressão, passa na base) |
| I-013 2b: leitura dos rótulos que falha para | `RotuloNo2b.test_leitura_dos_rotulos_que_falha_para_o_2b` | falha da API | passou |
| I-013 4: catraca parada no rótulo para na hora | `RotuloPerdidoNo4.test_catraca_parada_no_rotulo_para_na_hora_sem_gastar_a_espera`, `test_status_de_espera_do_rotulo_tambem_para` | os dois nomes de status | passou |
| I-013 4: catraca rodando ou verde não para; `--esperar-rotulo` segue | `test_catraca_rodando_ou_verde_nao_para_pelo_rotulo`, `test_com_esperar_rotulo_a_espera_continua` | falso positivo | passou (regressão, passam na base) |
| I-216: dry-run confere o merge com a base | `DryRunConfereOMerge.test_dry_run_com_a_base_a_frente_confere_o_merge_e_nao_o_head`, `test_dry_run_com_a_base_no_head_confere_o_head` | base à frente / no head | passou |
| I-194/I-077: local atrás avança (só fast-forward, preso ao sha) | `LocalAtrasAvanca.test_local_atras_avanca_e_o_1c_confere_o_head_do_servidor`, `test_branch_em_dia_nao_avanca`, `test_local_divergente_nao_avanca_e_para_no_passo_2`, `test_branch_usada_por_uma_arvore_nao_avanca`, `test_avanco_que_falha_para_no_passo_1` | em dia, divergente, em árvore, falha | passou |
| `test_2_remota_com_outro_head...` segue provando o mesmo | `tests.test_fechar.Fechar.test_2_remota_com_outro_head_e_o_conferido_mesclado_continua_parando` | com árvore usando a branch (linha nova do teste) | passou (OK, 1 teste) |

## Cenários e resultado real
Vermelho antes do verde, rodado por mim: `bin/forge-testes --vermelho cc4aec78c --modulos test_fechar_1c_branch_aberta,test_fechar_rotulo_perdido`.
```
vermelho: base=cc4aec78cf64 head=22ae29f985a1 módulos=test_fechar_1c_branch_aberta,test_fechar_rotulo_perdido (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-lote-i013-i077-i022.md
contagem: não prova (passa na base)=7; prova (asserção)=7
```
Os 7 que provam: dry-run com base à frente, avanço que falha, local atrás avança, leitura de rótulos que falha, rótulo no 2b, catraca parada no 4, status de espera. Os 7 que passam na base são guardas negativas do comportamento mantido (em dia, divergente, em árvore, sem rótulo, rodando ou verde, `--esperar-rotulo`, dry-run com a base no head); cada um é o teste que mata ao menos um mutante (I013-M4, M6, M7; I077-M2, M3, M5), e essa é a prova deles.

Mutação, 13 declarados, um por linha de guarda do diff (`bin/forge-mutante` uma vez por spec, porque as duas têm `pedido` distinto):
```
I013-M1..M7 · morreu (bin/forge-fechar:1360,1371,1372,1373,2344,2344,646) · rc=0
I077-M1..M6 · morreu (bin/forge-fechar:1990,2141,2142,2143,2144,2146) · rc=0
```
Conferi as guardas do diff contra a lista (2b com rótulo, n_pr, leitura, grep exato, passo 4, `--esperar`, awk f/anda, dry-run, srv_ref, worktree, fetch, ancestralidade, update-ref): todas têm mutante. `forge-mutante --cobertura` só lê Python e responde "não coberto: bin/forge-fechar" (script shell), por isso a conferência foi manual. As duas specs antigas editadas (`v047-h4-atualiza-branch`, `v0478-fechar-lote-2`) só ajustaram o trecho `de` ao código novo, com o mesmo teste alvo.

Observação sem achado: `test_fechar_1c_branch_aberta` leva 220 s no HEAD contra 50 s na base; custo de CI, não defeito.

## Revalidação (delta 22ae29f9..4b838669, A1 da segurança)
- ci: 4b8386690dae904c6931003e7adb31b7264bb7dc verde via 398209b9aab697347e4a69b130645cc0973b4816

`gh pr checks 1191`: todos os checks do run do 398209b9 passam (bateria, suíte 1..10/10, catraca, instalação, teto de pulados); o diff 4b838669..398209b9 é só `docs/reviews/` (G3.7).

Delta no meu domínio: `bin/forge-fechar` (o 2b antecipa as recusas do passo 3: mais de um OPEN, fork ou base diferente), `tests/test_fechar.py` (mock `rotulos_<n>`), `tests/test_fechar_rotulo_perdido.py` (teste novo) e o mutante I013-M8.

Vermelho do teste novo: `bin/forge-testes --vermelho 22ae29f9 --modulos test_fechar_rotulo_perdido`
```
vermelho: base=22ae29f985a1 head=ee04a33edde2 módulos=test_fechar_rotulo_perdido (restrito por --modulos)
...test_pr_de_fork_ou_de_outra_base_na_frente_para_o_2b_sem_enviar · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=7; prova (asserção)=1
```
Mutação do delta: `bin/forge-mutante tests/mutantes/v049-fechar-i013.json --base 22ae29f9` (base=22ae29f985a1): I013-M1..M8 todos `morreu` (M8 em bin/forge-fechar:1361). A linha de guarda nova (`awk ... exit !(n>1 || o)`) tem mutante.

Lacuna julgada: o ramo "um OPEN só, de fork ou de outra base" (condição `o` sem `n>1`) não tem teste, pois os dois casos do teste novo põem um 2.º PR aberto e o `n>1` já dispara. O mutante `n>1 || o` para `n>1` sobreviveria; o M8 (`exit 1`) não o pega. É lacuna de QA, de baixo risco (o passo 3 recusa o mesmo PR depois): recomendado, vira cartão.

## Achados
- A1 (recomendado) tests/test_fechar_rotulo_perdido.py:46 · falta caso com um OPEN só, de fork ou de outra base (sem 2.º PR) e mutante `n>1 || o` para `n>1`; hoje só o ramo n>1 é provado. Vira cartão depois do merge.
