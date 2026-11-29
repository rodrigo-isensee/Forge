---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-merge-so-merge-commit
commit: d08bfc5434a14f52ced35ac66e392993849b8c27
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 MERGE-SO-MERGE-COMMIT-NA-DEVELOP (E14.306, PR 1009, 1ª rodada)

## Achados
- A1 (bloqueante) tests/test_hook_parecer.py:22 · `AMBIENTE_GIT` próprio (usado em :50, :110, :115) reprova `test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico`; montar com `ambiente_git.sem_manutencao`. Reproduzido local, falha também no CI (parte 3/5).
- A2 (bloqueante) tests/apoio_volta_unica.py:233 · `MEDIDA_DO_CORPUS` não foi atualizada: corpus mede 6092245 contra o teto 6089985 (+2260, 0,038%); `test_corpus_nos_dois_hooks` cai local e no CI (parte 4/5). Registrar a medida e a prova em tests/provas/v0479-corpus-custo.md.

## Critério → teste → resultado
Sem especificação de UX: critérios do brief e da ordem do dono (recusar `--squash` e `--rebase`, avisar o merge sem método, na develop e na homolog; liberar `--merge`).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| squash e rebase na develop recusam com o comando certo | test_squash_e_rebase_na_develop_recusam_com_o_comando_certo | `--squash`, `--rebase` | passou; vermelho na base |
| promoção develop para homolog em squash recusa | test_squash_na_promocao_a_homolog_recusa | base homolog | passou; vermelho na base |
| sem método só avisa (saída 0, systemMessage) | test_sem_metodo_avisa_o_usuario_e_passa | sem método | passou; vermelho na base |
| valor de opção e depois de `--` não são método | test_valor_de_opcao_e_depois_do_traco_duplo_nao_sao_metodo | `--`, `--squash=false`, opção valorada | passou; vermelho na base |
| `--merge` libera sem aviso | test_merge_commit_passa_sem_aviso | método certo | passou (passa na base, não prova sozinho) |
| base fora da develop e da homolog não confere método | test_base_fora_da_develop_e_da_homolog_nao_confere_o_metodo | base `release` | passou (passa na base, não prova sozinho) |
| fixtures de liberação seguem liberando | 8 fixtures em tests/hooks/parecer/ (ganharam `--merge`; a da promoção ganhou `aviso`) | liberação | passou nas partes do CI sem falha de hooks |
| corpus de custo dentro do teto | test_hooks_volta_corpus.test_corpus_nos_dois_hooks | teto de interpretador | FALHOU (A2) |
| leitura estática do ambiente git | test_ambiente_git, ponto único de `git` | ponto único | FALHOU (A1) |

## Cenários e resultado real
- CI do head d08bfc5434a1: vermelho. `bateria`, `suíte parte 3/5` e `parte 4/5` falham pelos dois achados acima; partes 1, 2 e 5, `bateria (pareceres)`, passos, 3.14 e instalação passam; a catraca espera o rótulo. Por isso o parecer não grava a linha de CI verde.
- vermelho (rodado por mim): `vermelho: base=1bc336800b4f head=d08bfc5434a1 módulos=test_hook_parecer`; revertidos à base changelog.d/v048-merge-so-merge-commit.md e hooks/parecer.py; 4 provam (asserção), 2 passam na base (liberação); rc=0.
- mutantes: `bin/forge-mutante tests/mutantes/v048-merge-so-merge-commit.json tests/mutantes/v048-merge-so-merge-commit-2.json --processos 3`: E14306-M1 a M14 morreram, rc 0. `--cobertura --base 1bc33680`: todas as condições mudadas cobertas; só a linha `spec editada · tests/mutantes/v0478-guardas-parecer.json` (edição declarada da spec antiga).
- corpus: reproduzi A2 (`6092245 interpretador, acima do teto de 6089985`). Reproduzi A1 (`test_ambiente_git`, 3 linhas de test_hook_parecer.py).
- A mensagem da recusa traz o comando certo com `--merge --match-head-commit <sha do head conferido>`, como pediu o dono.
