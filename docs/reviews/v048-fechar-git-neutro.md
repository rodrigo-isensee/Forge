---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-git-neutro
commit: 7f1034d8e90a8ff446dd55b2f2a462eba3e0ce2e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1011, PR 1095, 1ª rodada no head 7f1034d8)

Escopo lido: `git diff 139e8663..7f1034d8` (Base-sha do brief): `bin/forge-fechar`, `tests/test_fechar_git_neutro.py`, `tests/test_fechar.py` (1 linha), `tests/mutantes/v048-fechar-git-neutro.json` e `-2.json`, `changelog.d/v048-fechar-git-neutro.md`. Item da etapa E14.1001 (SEG-GIT-FORA-DO-SANDBOX, grupo D7).

## Verificação
- ci: 7f1034d8e90a8ff446dd55b2f2a462eba3e0ce2e verde
- Fonte do CI: `gh pr checks 1095` no head 7f1034d8, run 46605513376: suíte 1/5 a 5/5, bateria (passos, verificações longas, python 3.14), instalação, teto de pulados e catraca (conferência) verdes; os pulados são só os jobs de push na develop.
- Testes do diff, à mão: `python3 -m unittest tests.test_fechar_git_neutro` · 5 testes, OK; `tests.test_fechar.Fechar.test_lsremote_exato_um_ajudante_unico_le_a_branch_remota` · OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 --base 139e8663` nas duas specs · M1 a M9 morreram (o M4 morre por erro do teste declarado).
- Cobertura das guardas: `bin/forge-mutante --cobertura --base 139e8663` · rc=0.
- shellcheck `bin/forge-fechar`: limpo.
- Tamanho (H1): 47 linhas de código em `bin/forge-fechar`, um comportamento (config do git por caminho); dentro do teto.

## Leitura (checklist)
1. Escopo: todo `git` do script (também o `com_teto git ...` do `push --delete` e do `ls-remote`) passa pela função `git`, e a config vai pelo ambiente (`GIT_CONFIG_COUNT`, depois das chaves herdadas), sem mudar o argv. Leitura e plumbing rodam sem fsmonitor, ganchos e `log.showSignature`, com filtros zerados e drivers de merge em `false` fora da lista de subcomandos sem filtro, como o GIT_NEUTRO do forge-check. O push mantém os ganchos: o teste prova que o pre-push da cópia roda.
2. Fora do brief, mas aceito:
   - commit e merge com ganchos ativos. O `--corte` faz `git merge` e `git commit -a` (L1737, L1739, L1842). Zerar os ganchos aí equivaleria ao `--no-verify` que o `R-VERIFY` proíbe, então a extensão é a leitura certa da regra.
   - a linha do `tests/test_fechar.py`. O teste conta a palavra `ls-remote` no texto da fonte, e o padrão do `case` novo a contaria como chamada. Sem o ajuste, a suíte fica vermelha.
3. Legibilidade: a classificação por subcomando cabe numa função só. Os comentários citam `git_neutro` e `git_envio`, que não existem como funções, só como nomes de caminho (A3).
4. Erros: config de filtros ilegível para antes do git (`return 128`, testado). `GIT_CONFIG_COUNT` herdado fora da forma para antes de qualquer git, e o teste prova que o `$(...)` do valor não roda.
5. Segurança: veja A1. O envio continua executando o que a config da cópia manda (ganchos, filtros e drivers no merge e no commit). É o risco aceito do `R-VERIFY`, e o pre-push da mesma config já roda logo depois.
7. Testes: comportamento por subprocesso, com git falso que registra a config recebida. O push só é coberto pelo teste do pre-push. Nenhum teste do diff exercita commit ou merge (A2).
9. Commits: um commit `fix(fechar)` coerente.

## Achados
- A1 (recomendado) bin/forge-fechar:133 · `log` está na lista sem filtro, mas o `git log -G` (L1805, `--corte`) roda o `diff.<drv>.textconv` da config da cópia; o `GIT_FILTRO_RE` (L116) não zera `textconv`. Herdado do GIT_NEUTRO do forge-check. Cartão para a segurança: incluir `diff.*.textconv` ou `--no-textconv`.
- A2 (recomendado) bin/forge-fechar:126 · O M4 só tira o `push`, e nenhum teste do diff passa por commit ou merge: tirar `commit` ou `merge` da lista ficaria verde. Sugestão: um teste do `--corte` que prove o pre-commit/commit-msg rodando.
- A3 (recomendado) bin/forge-fechar:114 · Os comentários falam em `git_envio` e `git_neutro` como funções, e elas não existem (o caminho sai do `case` em `git_ambiente`). Sugestão: dizer "caminho de envio" e "caminho neutro".

## Parecer
Aprovado. O pedido está implementado: um git único, leitura sem fsmonitor, ganchos nem filtros, e envio com os ganchos ativos, provado pelo pre-push. As guardas novas têm mutante que morre, e o CI do head 7f1034d8 está verde. As duas extensões fora do brief são justificadas, pelo `R-VERIFY` e pela suíte. Os três achados são recomendados e viram cartão depois do merge (`R-REVIEW`):
- O A1 é uma lacuna anterior, herdada da especificação de paridade com o forge-check, e não uma regressão do diff. A sonda: `textconv` na config da cópia, `*.json diff=x` em `.git/info/attributes` e `git -c core.fsmonitor= -c log.showSignature=false log -1 -G'"version"' -- .claude-plugin/plugin.json`. O resultado foi o arquivo-marca criado, ou seja, o `textconv` rodou.
