---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-cache-modulo
commit: a03a784ed1fad14184a17b6db07f05414e86262a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 brief-cache-modulo (E1.1572)

PR 1408, PR-A do desenho `docs/arquitetura/v049-brief-gerar-cache-lote.md` (§2 N1, §6 T5, T6, T7, T8): o módulo `bin/forge_check_brief_cache.py` (cache em processo, conferência de frescor, listagem de briefs), ainda sem chamador. Diff contra a base e6738ce2: 1 módulo, 1 teste (19 casos), 1 spec de mutantes (8), fragmento de changelog e índice. Sem UI, API nem segurança com gatilho.

- ci: a03a784ed1fad14184a17b6db07f05414e86262a verde

`gh pr checks 1408` no head: suíte 1/10 a 10/10, instalação, teto de pulados, árvore provada, catraca (conferência) e bateria (passos, pareceres, verificações longas, suíte verde) passaram; `bateria (espera parecer)` pendente por falta deste parecer. Suíte inteira não rerrodada localmente.

## Critério → teste → resultado
| Critério (desenho) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| N1: memo por chamada, uma conta por chave | Contexto.test_calcula_uma_vez_por_chave | chave repetida | passou |
| N1: descartar após arquivamento (R12) | Contexto.test_descartar_recalcula | memo cheio | passou |
| T5: nada em variável de módulo | Contexto.test_dois_contextos_nao_dividem_o_memo | dois contextos | passou |
| T8: mesmo conteúdo em raízes distintas | ChaveDoPedido.test_mesmo_conteudo_em_raizes_diferentes_nao_colide | colisão entre raízes | passou |
| Chave: realpath e sha dos bytes | ChaveDoPedido.test_link_para_o_mesmo_pedido_da_a_mesma_chave, test_bytes_diferentes_dao_chaves_diferentes | link; bytes mudados | passou |
| Listagem: ordem das raízes, nome na forma | BriefsDasRaizes.test_lista_os_briefs_de_cada_raiz_na_ordem_das_raizes, test_nome_fora_da_forma_fica_de_fora | nome com espaço, oculto, sem extensão | passou |
| Listagem: `docs` ou `docs/briefs` link, entrada link ou pasta | test_pasta_briefs_que_e_link_fica_de_fora, test_pasta_docs_que_e_link_fica_de_fora, test_brief_que_e_link_ou_pasta_fica_de_fora | leitura fora da raiz | passou |
| Listagem: raiz sem briefs; um scandir por raiz | test_raiz_sem_briefs_nao_quebra, test_um_scandir_por_raiz | raiz ausente; N raízes = N scandir | passou |
| T7: começo do Histórico diferente recalcula | Frescor.test_comeco_diferente_da_none, test_comeco_diferente_recalcula_tudo | arquivamento, Histórico menor | passou |
| T6: conferida nova de etapa do lote recusa; de fora do lote grava; sem linha que confere não recalcula | test_conferida_nova_de_etapa_do_lote_recusa, test_conferida_nova_de_etapa_fora_do_lote_grava, test_sem_linha_que_confere_nao_recalcula, test_linhas_novas_com_o_comeco_igual | K-166 no instante da gravação | passou |

Cada teste responde a um item do desenho (N1, T5 a T8); T1 a T4 (N2, disco) estão fora do PR por decisão (Q1 do desenho).

## Execução
- Local, só o módulo afetado: `python3 -m unittest tests.test_brief_cache_modulo` · `Ran 19 tests ... OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho e6738ce26226c28416309cd2b438a43a034084d1 --modulos test_brief_cache_modulo` devolveu "não prova (passa na base)" nos 19, embora liste `bin/forge_check_brief_cache.py` como revertido à base (arquivo novo, ausente na base: `git cat-file -e e6738ce26226:bin/forge_check_brief_cache.py` falha). Resultado da ferramenta tratado como falso negativo dela (ver Melhoria vista). Prova à mão: cópia só com o teste, sem o módulo, `python3 -m unittest tests.test_brief_cache_modulo` · `Ran 1 test ... FAILED (errors=1)` (ImportError), e cada mutante abaixo derruba o seu teste.
- Mutação: `bin/forge-mutante tests/mutantes/v049-brief-cache-modulo.json` recusou duas vezes: `o semáforo da máquina saiu 3 e a máquina está acima do teto` (semáforo indisponível no sandbox; load1/nproc 1.00). Sem veredito da ferramenta; não contornei o portão. Rodei os mesmos 8 trechos `de`/`para` à mão, numa cópia em `$TMPDIR` com os testes declarados de cada um: M1, M2, M3, M4, M5, M7, M8, M9 · todos morreram.
- Cobertura: `bin/forge-mutante --cobertura --base e6738ce26226c28416309cd2b438a43a034084d1` · linhas 24, 44, 49, 59 e 71 cobertas por M1, M3, M4, M5, M7, M8 e M9. Linhas de guarda sem mutante declarado: nenhuma.
- Mutantes extras meus, mesma cópia, suíte do módulo: remover `frozenset(cobres) &` (o filtro pelo lote), remover `sorted(`, `except OSError` trocado, `return depois[len(antes):]` trocado por `depois`, `descartar` sem `clear()` · todos morreram.
- Carga: cgroup sem `cpu.pressure`; carga da máquina alta durante a rodada (`/proc/loadavg` 5,46), irrelevante para testes de 0,03 s.

## Bordas verificadas na leitura da especificação
Pasta `docs` link, `docs/briefs` link, brief link ou pasta, nome fora da forma, raiz inexistente, Histórico menor que o instantâneo, linha nova de etapa fora do lote. Sem lacuna aberta.
