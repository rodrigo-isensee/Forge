---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-mp6
commit: 1d4677fd28bf8e40d0a6774cafd938942b4f993c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 limpeza-mp6 (E14.696, volta 1, delta b8618c44..1d4677fd)

- ci: 1d4677fd28bf8e40d0a6774cafd938942b4f993c verde

## Revalidação do achado anterior
- A1 (pasta solta com clone aninhado): resolvido. `limpar_antigos` agora procura `.git` em qualquer nível da solta (o `.git` quebrado também) e a deixa; `test_solta_com_clone_dentro_fica` cai na base b8618c44 e passa no head.
- Caso novo do delta (clone de branch apagada sem merge, commit enviado só ao clone): `preso_na_copia` soma a ponta das refs remotas do clone; `test_clone_de_branch_enviada_e_apagada_sem_merge_fica` cai na base e passa no head. Com PR (`refs/pull/N/head` guarda o commit) o clone sai: `test_clone_de_branch_apagada_com_pr_sai` (passa na base também; a guarda é o mutante M23).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Solta com repositório dentro fica | test_solta_com_clone_dentro_fica, test_git_quebrado_nao_e_solta | `.git` abaixo do topo | passou |
| Commit só no clone (branch apagada sem merge) fica | test_clone_de_branch_enviada_e_apagada_sem_merge_fica | ref remota velha | passou |
| Head guardado por PR conta como na origem | test_clone_de_branch_apagada_com_pr_sai | refs/pull/*/head | passou |
| Worktree `.git` arquivo fica | test_worktree_antiga_fica | worktree | passou |
| Demais (sujo, stash, recente, outro origin) | testes da 1ª rodada | n/a | passaram |

## Cenários e resultado real
- Arquivo mudado: `python3 -m unittest tests.test_forge_fechar` 69 testes OK; `tests.test_fechar` 115 testes OK.
- Vermelho (`bin/forge-testes --vermelho b8618c44 --modulos test_forge_fechar`): `vermelho: base=b8618c4418f4 head=1d4677fd28bf`, prova por asserção: test_clone_de_branch_enviada_e_apagada_sem_merge_fica e test_solta_com_clone_dentro_fica; nenhum cai no head.
- Mutantes: as 3 specs (`tests/mutantes/v048-limpeza-mp6{,-2,-3}.json`, `--processos 3`) rc=0; M22, M23 e M24 (um por linha de guarda mudada no delta) morreram. Conferi a lista contra o diff: as 3 guardas novas (for-each-ref, refs/pull, find .git) têm mutante.
- CI do head: `gh pr checks 1045` no sha 1d4677fd sem pendente nem vermelho (skipping são os jobs de push na develop).
