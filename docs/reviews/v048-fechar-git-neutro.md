---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-git-neutro
commit: 7d33d981e5a44090cdaf81f010bcc2d3a6b64652
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1018, PR 1095, revalidação da volta 1 no head 7d33d981)

Delta lido: `forge-check parecer delta docs/reviews/v048-fechar-git-neutro.md`, intervalo `7f1034d8..7d33d981`: `bin/forge-fechar`, `tests/test_fechar_git_neutro.py`, `tests/test_fechar.py` (1 linha), `tests/mutantes/v048-fechar-git-neutro-3.json`. A 1ª rodada (head 7f1034d8, aprovada com A1 a A3 recomendados) fica como base; aqui, só o delta.

## Verificação
- ci: 7d33d981e5a44090cdaf81f010bcc2d3a6b64652 vermelho
- Fonte do CI: `gh pr checks 1095`, run 46620869482: `suíte (python 3.12, parte 6/10)` falhou em `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` (ver A4); as outras partes da suíte, a instalação, as baterias de passos, verificações longas e python 3.14 e a catraca (conferência) verdes.
- O mesmo teste, à mão no head: `FAILED (failures=1)`.
- Testes do delta, à mão: `python3 -m unittest tests.test_fechar_git_neutro tests.test_fechar.Fechar.test_lsremote_exato_um_ajudante_unico_le_a_branch_remota` · 10 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-fechar-git-neutro-3.json` · M10 a M15 morreram (rc=0).
- shellcheck `bin/forge-fechar`: limpo.

## Leitura do delta
- A1 da 1ª rodada, resolvido: `git log -1 --no-textconv` na busca da marca (L1811), com teste que põe `diff.ev.textconv` na cópia e prova que a marca não nasce (M15).
- A2 da 1ª rodada, resolvido: `EnvioComGanchos.test_commit_e_merge_do_corte_rodam_os_ganchos_da_copia` prova o commit-msg no commit e o post-merge no merge do `--corte`; M13 e M14 tiram `commit` e `merge` da lista e morrem.
- A3 da 1ª rodada, resolvido: os comentários dizem "caminho neutro" e "caminho de envio"; `grep git_neutro\|git_envio bin/forge-fechar` não acha mais.
- Submódulo (A1 da segurança): `status --ignore-submodules=all` e o clone com `.git/modules` ou gitlink `160000` no índice fica (L800-L801); teste com filtro na config do submódulo, M11 e M12. O `$d` lido em `preso_na_copia` existe nos dois chamadores (`local d` em `limpar_clones` e `limpar_antigos`).
- Busca preguiçosa (A2 da segurança): `GIT_NO_LAZY_FETCH=1` e `GIT_ALLOW_PROTOCOL=none` fora de `fetch`, `ls-remote` e do caminho de envio (L130); teste com `uploadpack` de promisor, M10.
- O ajuste em `tests/test_fechar.py` exclui o padrão `|ls-remote)` do `case` novo, mesmo motivo da 1ª rodada.

## Achados
- A4 (bloqueante) bin/forge-fechar:800 · A linha do `status --porcelain` mudou e as specs antigas não: `tests/mutantes/v0474-mp6-disco-2.json:16` (M10) e `:26` (M12), `tests/mutantes/v048-limpeza-mp6.json:36` (M4) e `:47` (M5) têm o `de` fora da fonte. CI parte 6/10 vermelho. Alinhe as quatro no mesmo commit (AR-12).

## Parecer
Reprovado. Os três achados da 1ª rodada estão resolvidos e as guardas novas têm mutante que morre, mas o CI do head está vermelho por defeito do próprio delta: a mudança de L800 deixou quatro mutantes de specs anteriores com o `de` fora da fonte (A4, classe AR-12, 6.ª vez). Na volta, só A4: alinhar o `de` das quatro specs à linha nova e o CI verde no head.
