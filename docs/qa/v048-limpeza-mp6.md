---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-mp6
commit: b8618c4418f48228fce3dc602b3b7fbaab81fc90
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 limpeza-mp6 (E14.693, 1ª rodada)

- ci: b8618c4418f48228fce3dc602b3b7fbaab81fc90 verde

## Achados
- A1 (bloqueante) bin/forge-fechar:796 · a entrada "solta" (sem `.git` no topo) é apagada sem olhar dentro: pasta com clone aninhado e commit não enviado some (reproduzido, ver "Cenários"). Exigir que a solta não contenha `.git` em nível algum, ou aplicar o preso_na_copia aos aninhados.

## Critério → teste → resultado
Obrigação do pedido: nada com trabalho não enviado é apagado (mudança, stash, commit fora da origem, worktree ligada).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mudança/arquivo novo fica | LimparAntigos.test_clone_antigo_sujo_fica | árvore suja | passou |
| Commit não enviado fica | test_clone_antigo_com_commit_nao_enviado_fica | commit fora da origem | passou |
| Stash fica | sonda minha (stash) e LimparClones.test_stash_fica | stash | passou |
| Worktree ligada fica | sonda minha; LimparClones.test_clone_com_worktree_ligada_fica | worktree | passou |
| `.git` quebrado fica | test_git_quebrado_nao_e_solta | `.git` não pasta | passou |
| Recente (menos de 2 dias) fica | test_solta_antiga_sai_e_a_mexida_fica, test_clone_recente_de_branch_apagada_fica | limite de 2 dias | passou |
| Outro origin, branch viva não mesclada, HEAD órfão ficam | testes homônimos | origin, mescla | passou |
| Solta que contém repositório aninhado com trabalho | sonda minha (não commitada) | `.git` abaixo do topo | FALHOU (A1) |

## Cenários e resultado real
- Arquivo mudado: `python3 -m unittest tests.test_forge_fechar` · 65 testes, OK.
- Vermelho (`bin/forge-testes --vermelho ac09128448b0 --modulos test_forge_fechar`): `vermelho: base=ac09128448b0 head=b8618c4418f4`, rc=0; 4 provam por asserção (de_branch_apagada_sai, mesclado_e_destacado_na_develop_saem, commit_enviado_por_outra_copia_sai, solta_antiga_sai_e_a_mexida_fica), 61 não provam (já passavam na base, esperado).
- Mutantes (3 specs, 21 mutantes, `--processos 3`): todos `morreu`, rc=0. `--cobertura --base ac09128448b0`: "não coberto: bin/forge-fechar" é a listagem genérica do arquivo, sem condição nova apontada sem mutante.
- Sonda A1: `wt/pasta-solta/repo` (clone com commit local não enviado, sem `.git` em `pasta-solta`), tudo com 3 dias: `pasta-solta` apagada com o commit. A mesma sonda com stash, worktree ligada e arquivo ignorado: a cópia ficou.
- CI do head: `gh pr checks 1045` sem pendente nem vermelho (skipping são os jobs de push na develop).
- Bug: severidade alta (perda de commit não enviado, contorno só fora da ferramenta); descrito no A1, sem arquivo separado.
