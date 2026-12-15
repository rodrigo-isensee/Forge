---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-enviadas
commit: 402189ce22ee6ee30854aabcd9bf05e28d8f9d83
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, forge-copia varrer --enviadas (PR 1500, revalidação da volta E1.2331, E1.2340)

Revalidação incremental, em cópia própria (`forge-copia clone --revisao`), no `Revisar-sha` `402189ce`. O head do PR (`a655b881`) soma só os pareceres de segurança e review em `docs/`. O QA anterior (aprovado em `91610fe4`, sobre `ae59b7f1`) não muda; reteste só o que a volta E1.2331 (desde `c4fbe56c`) mexeu no domínio do QA. A junção da develop (`e82a802e`) entrou só como base: `scripts/placar-mutacao.py`, `tests/test_placar_duracao.py`, `tests/mutantes/v049-placar-duracao.json` e a parte do `bin/forge-testes` e do `tests/test_testes_tocados.py` que cita o placar vêm da develop e não são desta entrega.

- ci: 402189ce22ee6ee30854aabcd9bf05e28d8f9d83 verde
`gh api .../commits/402189ce.../check-runs`: suíte 10/10, `teto de pulados`, `instalação`, `bateria (passos/pareceres/python 3.14/verificações longas/suíte verde, falta parecer)`, `catraca (conferência)` da rodada final e os 9 jobs `mutação (specs do diff)` verdes, nenhum vermelho nem pendente fora de `catraca`, `catraca (conferência)` (a 1.ª rodada vermelha delas pede só o parecer) e `bateria`. Não rodei a suíte inteira.

## O que a volta mudou (delta no domínio do QA)
`forge-check parecer delta` lista: `bin/forge-copia`, `tests/test_forge_copia_varrer.py`, as specs `-2`, `-3` e a nova `-6`, e o fragmento do changelog. A mudança de comportamento: no clone, o critério de `enviada()` passa de `--branches` para `--exclude=refs/remotes/* --all` (achado A1 da segurança em `c4fbe56c`: commit guardado só em tag ou nota local liberava a cópia).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1 (A1 da segurança): commit só em tag local ou em nota local, com a ref remota velha, segura o clone | `Enviadas.test_commit_so_em_tag_ou_nota_local_fica` | ref que não é branch (tag e notas) | passou; vermelho na base `e82a802e` |
| Worktree não responde pelas refs do principal | `Enviadas.test_worktree_nao_responde_pelas_branches_do_principal` | worktree × clone | passou (spec `-3`, mutante morreu no CI) |
| Ref remota velha e reflog seguram (critério já aprovado, agora com `--all`) | `Enviadas.test_ramo_remoto_velho_e_commit_so_no_reflog_ficam` | `refs/remotes` excluído | passou (specs `-2`) |
| Specs realinhadas ao texto novo | specs `-2` e `-3` | trecho `de` casa o código | mutantes mortos nos jobs do CI |

## Vermelho antes do verde
`bin/forge-testes --vermelho e82a802e --modulos test_forge_copia_varrer`, saída 0:
`vermelho: base=e82a802e52d3 head=402189ce22ee módulos=test_forge_copia_varrer (restrito por --modulos)`
`tests.test_forge_copia_varrer.Enviadas.test_commit_so_em_tag_ou_nota_local_fica · H=ok · B=falha · prova (asserção)`
`contagem: não prova (passa na base)=53; prova (asserção)=1` (os 53 são anteriores à volta). Rodei a classe: `python3 -m unittest tests.test_forge_copia_varrer.Enviadas`, `Ran 14 tests`, `OK`.

## Mutação
Pela decisão do dono de 15/12 09:32, a prova é a dos jobs `mutação (specs do diff)` do CI no `402189ce`, todos verdes, incluindo `tests/mutantes/v049-copia-varrer-enviadas-6.json` (o mutante que volta ao `--branches` morre pelo teste da tag e da nota), as specs `-2` e `-3` (realinhadas) e as demais da entrega. Não rodei mutação local. A linha de guarda mudada no diff da volta (a lista de refs do `rev-list`) tem mutante declarado.

## Cenários e resultado
- Leitura do delta contra as bordas: a nota é testada com a ref `refs/notes/commits` apontando o commit solto; tag leve também; `--all` com `--exclude=refs/remotes/*` mantém a ref remota velha fora do critério (E1.2177), então o ls-remote de agora continua a única prova de envio. Worktree segue sem `--all` (as refs são do principal). Não achei defeito.
- Acessibilidade, E2E de navegador e janela de carga: não se aplicam (CLI da fábrica; sem rodada de velocidade).
