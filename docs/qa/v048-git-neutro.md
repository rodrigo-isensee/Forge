---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-git-neutro
commit: 1ea120bab8596179c96c1c3241160dc8ebdf9aa6
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-git-neutro (E14.293, PR 996, delta da volta 1: 86cfe853..1ea120ba)

- ci: 1ea120bab8596179c96c1c3241160dc8ebdf9aa6 verde

`gh pr checks 996` no head 1ea120ba (run 46247994387): suíte 3.12 partes 1/5 a 5/5, instalação, passos, python 3.14, verificações longas, árvore já provada: pass (bateria (pareceres), bateria e catraca esperam parecer ou rótulo).

## Revalidação dos achados da 1.ª rodada
- A1 (corpus acima do teto): resolvido; suíte parte 4/5 verde no head; prova do custo em `tests/provas/v0479-corpus-custo.md`.
- A2 (env_limpo sem `sem_manutencao`): resolvido; `tests/test_git_neutro.py:30` monta o ambiente por `sem_manutencao`.
- A3 (test_marca_que_nao_mede_nao_envia): parte 1/5 verde no head; falso de git ajustado; 44 testes de `test_git_neutro` e `test_fechar_corte` passam local.
- A4 (M4 morria por erro): M4 agora `morreu` sem `(erro)`, por asserção.
- A5 (código 1 não prova na base): permanece como guarda de regressão declarada; não bloqueia.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| merge driver da pasta não roda, merge simulado conflita | test_s1_driver_de_merge_nao_roda_e_o_merge_simulado_conflita, test_s1_driver_de_merge_nao_roda_no_hook_parecer, test_driver_de_merge_zerado_e_false_e_nao_vazio | valor false, não vazio | passou |
| assinatura não roda gpg.program | test_programa_da_assinatura_nao_roda_no_log_nem_no_show | log.showSignature | passou |
| sem busca preguiçosa no clone parcial | test_clone_parcial_nao_busca_o_objeto_ausente | GIT_NO_LAZY_FETCH, GIT_ALLOW_PROTOCOL=none | passou |
| comando de rede mantém transporte | test_comando_de_rede_segue_com_transporte | GIT_REDE | passou (guarda de regressão) |
| leitura das chaves e cache | test_leitura_guardada_e_por_ambiente, test_subcomando_da_lista_nao_le_e_a_leitura_vale_uma_vez_por_pasta | teto do corpus | passou |
| falso de git acha o subcomando após opções globais | tests/test_fechar_corte.py | opções globais | passou |

## Cenários e resultado real
Vermelho (`bin/forge-testes --vermelho 62d6f42f1c5d68e539b52269f274d5dc5e821883 --modulos test_git_neutro`): `vermelho: base=62d6f42f1c5d head=1ea120bab859`; prova (asserção)=12; não prova (passa na base)=2 (test_codigo_1_do_config_e_nenhuma_chave_e_o_comando_roda e test_comando_de_rede_segue_com_transporte, guardas de regressão do comportamento que não muda).

Mutantes (`bin/forge-mutante tests/mutantes/v048-git-neutro.json tests/mutantes/v048-git-neutro-2.json tests/mutantes/v048-git-neutro-3.json --processos 2`, rev=1ea120bab859): M1 a M18 todos `morreu`, nenhum `(erro)`; M13 a M18 por asserção. Sem sobrevivente.

Local: `python3 -m unittest tests.test_git_neutro tests.test_fechar_corte`: 44 testes, OK. Suíte inteira não rodada (PARECER-LE-O-CI).
