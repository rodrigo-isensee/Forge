---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-git-neutro
commit: 86cfe853e49d9faa8006ffd030db4046f592fb90
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 2
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-git-neutro (E14.257, PR 996, 1ª rodada)

CI do head 86cfe853e49d9faa8006ffd030db4046f592fb90 vermelho: `gh pr checks` mostra falha em suíte 3.12 partes 1/5, 3/5 e 4/5 (e `bateria`); partes 2/5 e 5/5, instalação, passos, python 3.14 e verificações longas passam.

## Achados
- A1 (bloqueante) tests/test_hooks_volta_corpus.py:218 · test_corpus_nos_dois_hooks falha no CI do head (processos do corpus acima do teto); o custo "+0,008%" declarado não vale. Bug v048-git-neutro-1.
- A2 (bloqueante) tests/test_git_neutro.py:31 · test_ambiente_git recusa o módulo: env_limpo() não é montado com sem_manutencao. Bug v048-git-neutro-2.
- A3 (recomendado) tests/test_fechar_corte.py:1 · test_marca_que_nao_mede_nao_envia falhou na parte 1/5; autor confirma se é do diff ou instável (não reproduzi, sem rerrodar suíte).
- A4 (recomendado) tests/mutantes/v048-git-neutro.json:38 · M4 morre por erro do teste, não por asserção; reforçar com asserção no código 128.
- A5 (recomendado) tests/test_git_neutro.py:1 · test_codigo_1_do_config_e_nenhuma_chave_e_o_comando_roda passa na base (guarda de regressão, não prova); ok se declarado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| G1 fsmonitor/hooksPath neutros | test_fsmonitor_nao_roda_no_git_direto, test_s4_fsmonitor_da_pasta_do_agente_nao_roda_no_hook, test_gancho_da_pasta_nao_roda | pasta do agente hostil | passou |
| G1 filtros zerados | test_filtros_do_info_attributes_e_do_gitattributes_nao_rodam | info/attributes | passou |
| leitura falha, não roda | test_leitura_da_config_falha_e_o_comando_nao_roda | rc>1 | passou |
| cache por pasta/ambiente, lista sem leitura | test_leitura_guardada_e_por_ambiente, test_subcomando_da_lista_nao_le_e_a_leitura_vale_uma_vez_por_pasta | teto do corpus | passou |
| código 1 = sem chave | test_codigo_1_do_config_e_nenhuma_chave_e_o_comando_roda | rc=1 | passou (não prova na base) |
| custo do corpus | test_corpus_nos_dois_hooks | teto | falhou no CI |

## Cenários e resultado real
Vermelho (`bin/forge-testes --vermelho 62d6f42f1c5d68e539b52269f274d5dc5e821883 --modulos test_git_neutro`): `vermelho: base=62d6f42f1c5d head=86cfe853e49d`; contagem: não prova (passa na base)=1; prova (asserção)=7.

Mutantes (`bin/forge-mutante tests/mutantes/v048-git-neutro.json tests/mutantes/v048-git-neutro-2.json`): M1 a M12 todos `morreu` (M4 por erro do teste sob o mutante, controle verde). Sem sobrevivente.

CI: não rodei a suíte; leitura do check-run do head (PARECER-LE-O-CI).
