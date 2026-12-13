---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: 0deee7c382f17aa63ea09a192b3bd9bb01634aa8
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049-merge-esperar-pareceres (E1.1898, PR 1446)

Contagem por severidade: crítica 0 · alta 1 · média 0 · baixa 0. Veredito: reprovado. Os 19 testes, os mutantes e o vermelho provam o que o desenho E1.1887 pede (A1 a A5), mas o `case` do avanço só aceita parecer chamado `<pedido>.md`, e o parecer real tem o nome da branch: a junção sozinha nunca sai no fluxo de verdade (A1 abaixo).

`gh pr view 1446`: head `4c109f00`; depois de `0deee7c3` só os commits de parecer do review e da segurança (`git diff --stat`: `docs/reviews/…md`, `docs/security/…md`). Nenhum código novo.

## Achados
- A1 (bloqueante) bin/forge-fechar:2397 · o case só aceita docs/<pasta>/<pedido>.md (v049.md); o parecer real é docs/<pasta>/<branch-sem-prefixo>.md: o 1º parecer real para a espera com rc 1 e a junção automática nunca ocorre; o corpus de teste usa só <pedido>.md
- A2 (recomendado) tests/test_fechar_esperar_pareceres.py:110 · A5 (--admin) só tem o falso de test_fechar.py que recusa; passa também na base (nenhuma prova vermelha); o código nunca monta --admin, então o teste guarda regressão, não a mudança
- A3 (recomendado) tests/mutantes/v049-merge-esperar-pareceres.json:1 · ao corrigir A1, declarar mutante para o nome derivado da branch (aceita x.md da branch x; outro nome para) e teste do a1_i com os 3 pareceres pelo nome da branch

## Critério → teste → resultado
Obrigações: os ataques A1 a A5 do desenho E1.1887 (VEL-MERGE-AUTOMATICO), sem `CA-n` de UX (mudança de CLI).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 (i) head avança só por commits de parecer, merge preso ao head final | test_a1_i_pareceres_em_commits_avancam_e_juntam_no_head_novo | 3 commits de um pai | passou (vermelho na base: erro) |
| A1 (ii) código no commit para | test_a1_ii_commit_de_codigo_na_espera_para | código sozinho e junto do parecer | passou (vermelho) |
| A1 (iii) merge da develop na espera para | test_a1_iii_merge_da_develop_na_espera_para | 2 pais | passou (vermelho) |
| A1 (iv) head que não descende para | test_a1_iv_head_nao_descendente_para | reescrita forçada | passou (vermelho) |
| A1 (v) forma do arquivo | test_a1_v_parecer_fora_do_pedido_ou_em_subpasta_para, test_a1_v_parecer_apagado_para | outro pedido, aceites/, modo executável, apagado | passou (vermelho) |
| A1 (vi) head do PR trocado depois da espera | test_a1_vi_head_do_pr_trocado_depois_da_espera_para | passo 6 | passou (vermelho) |
| A1 branch local, worktree, só remota, suja, apagada | test_a1_branch_local_com_worktree_avanca_por_ff, test_a1_branch_so_no_origin_avanca, test_a1_worktree_suja_para, test_branch_apagada_no_origin_na_espera_para | ref, árvore, CAS | passou (vermelho) |
| A2 parecer de outro commit espera até o prazo | test_a2_parecer_de_outro_commit_espera_ate_o_prazo_e_para | prazo 4s | passou (vermelho) |
| A3 rótulo do dono não esperado nem aplicado (rc 6) | test_a3_rotulo_ausente_sai_6_sem_merge | rótulo ausente | passou (vermelho) |
| A4 base trocada no GitHub | test_a4_base_trocada_na_espera_para | homolog e main | passou (vermelho) |
| A5 sem --admin nem --auto | test_a1_i (afirma ausência) e falso `gh pr merge` em test_fechar.py | merge preso ao head | passou; não prova vermelho (A2) |
| Reprovado ou outra violação para na hora | test_reprovado_para_na_hora_sem_esperar, test_violacao_que_nao_e_so_ausente_do_pedido_para_na_hora | pedido exato, rc 1 sem linha | passou (vermelho) |
| Sem a opção, o fechamento de sempre | test_sem_a_opcao_ausente_para_na_hora | uma conferência | passou; não prova (passa na base, guarda de regressão) |
| Passo 1 nunca passa o modo prévio | test_passo_1_nunca_passa_o_modo_previo | PREVIO-vaza | passou (vermelho) |
| Não combina com --promover/--corte/--laco/--lote/--limpar nem base fora | test_nao_combina_com_promover_corte_laco_lote_limpar_nem_outra_base | 7 casos | passou (vermelho) |
| Parecer com o nome real da branch (A1 deste parecer) | sonda S1 abaixo | nome de arquivo | FALHOU |

## Cenários e resultado real
- Testes: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_fechar_esperar_pareceres` na cópia no head `0deee7c3`: `Ran 19 tests in 29.133s · OK`.
- Vermelho: `bin/forge-testes --vermelho 7720723358ca075d5e77f3cbb34d4b135dcd77bd --modulos test_fechar_esperar_pareceres`:
  `vermelho: base=7720723358ca head=0deee7c382f1 módulos=test_fechar_esperar_pareceres (restrito por --modulos)`
  `revertidos à base: bin/forge-fechar, changelog.d/v049-merge-esperar-pareceres.md`
  `contagem: não prova (passa na base)=1; prova (asserção)=17; prova (exceção)=1` (saída 0; o que passa na base é `test_sem_a_opcao_ausente_para_na_hora`, guarda de regressão do fechamento de sempre).
- Mutação: `bin/forge-mutante` recusou (saída 2: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75"; `forge-pesado status`: livre). Rodei à mão, com a mesma troca `de`→`para` do JSON, uma cópia limpa por mutante (clone local), `PYTHONDONTWRITEBYTECODE=1` e os testes que cada mutante declara: E1 a E15, E20 a E24, E26, E27, E30, E31 de `v049-merge-esperar-pareceres*.json` e M1 a M4 de `v049-fechar-trava-orfa.json` (M1 com o trecho novo `else "$@" & fi`): todos morreram (rc 1 sob o mutante). Ressalva: é execução à mão, não a saída do `forge-mutante`; o `base=` e o placar da ferramenta não existem aqui.
- Equivalentes conferidos (E16, E17, E18, E19, E25, E28, E29), lidos contra o código, nenhum rodado: aceitos. E16 e E17: o `rev-list` e o `diff-tree` só rodam sobre sha já provados pelo `cat-file` e o `merge-base`; se falhassem, a saída vazia cai no `die` do `case`. E18 e E19: só corrida; falhando, o head local relido no passo 1c difere do conferido e para. E25: linha vazia nunca casa a expressão, então segue o `return 1`. E28: `mktemp` falho dá saída vazia e rc 1 sem linha, que para. E29: a substituição que falha já deixa `srv` vazio. Nenhum esconde guarda.
- Linhas de guarda do diff contra mutantes: `--esperar-pareceres` (E1, E27), descendência (E2), merge (E3), forma D, modo e pasta (E4 a E6), ramo de falha (E7), só remota (E8), worktree e CAS (E9, E10, E18, E19), srv vazio (E11, E29), `rc` (E14, E20), prazo (E15), classificação (E13, E21 a E26), `em_fundo` (E30, E31, M1). Nenhuma linha de guarda mudada sem mutante.
- Sonda S1 (a falha): `acao_1` grava `docs/qa/x.md` na branch `melhoria/x` (pedido `p1`) e envia; `forge-fechar` espera. Obtido: `RC 1 … parou na espera dos pareceres … com o commit … fora de parecer do pedido (A 100644 docs/qa/x.md); nada foi mesclado`. A segurança reproduziu o mesmo (S1 do parecer E1.1899). O parecer do próprio pedido tem nome `v049-merge-esperar-pareceres.md`, o do pedido seria `v049.md`: o fluxo real (docs/qa, docs/reviews, docs/security) cai nesse caminho. Correção e dono: o `tech-lead`, como indicado no A1 da segurança (aceitar também o nome derivado do `--ref`).
- Janela de carga: não é rodada de velocidade nem E2E; sem janela de cpu a registrar. Carga da máquina foi o motivo da recusa do `forge-mutante`.
- Sem E2E de navegador nem acessibilidade: a mudança é de linha de comando.

## Bugs
- A1: sem arquivo em `docs/qa/bugs/` (o brief manda commitar só o parecer); severidade alta, responsável `tech-lead`, passos e obtido na sonda S1 acima.

## CI
CI do head lido por `gh api …/commits/0deee7c3…/check-runs`: `CI` run 49166254313 concluído com sucesso (bateria (passos, python 3.14, verificações longas, pareceres), suítes 1 a 10 de 10, instalação, teto de pulados: todos success; `bateria (suíte verde, falta parecer)` success). Catraca: run 49166254265 falhou (parecer ausente, anterior); o run 49166356150 do mesmo sha terminou success.
- ci: 0deee7c382f17aa63ea09a192b3bd9bb01634aa8 verde
