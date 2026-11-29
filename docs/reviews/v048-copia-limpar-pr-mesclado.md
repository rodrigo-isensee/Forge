---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-copia-limpar-pr-mesclado
commit: f31f5910ef1475df6e0798b71607867df7c0cb6f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (melhoria/v048-copia-limpar-pr-mesclado, #1004, E14.318)

1ª rodada no head f31f5910, base 1bc33680. Diff: `bin/forge-copia` (+28 −5 de código, dentro do teto H1), fragmento em `changelog.d/`, 7 testes novos em `tests/test_forge_copia.py` e a spec `tests/mutantes/v048-copia-limpar-pr-mesclado.json` (7 mutantes). Um comportamento: no `limpar`, com a branch remota apagada, o commit contido no `refs/pull/<n>/head` de um PR MERGED do próprio repositório sai da conta do `rev-list`.

## Leitura
- Correção: o sha do PR entra depois do `--not` (`bin/forge-copia:304`), então só tira da conta os ancestrais do head do PR; commit não enviado de outra branch local (clone, `--all`) ou além do PR segue recusando (`test_commit_alem_do_pr_mesclado_fica`). O `fetch` do ref grava só `FETCH_HEAD`, fora do `--all`. Branch remota viva ou origin mudo (`:277`) mantém a regra de sempre; PR de fork, PR sem ref e PR que não contém o HEAD não valem.
- A consulta só roda quando o `rev-list` acha commit (`:302`); a mudança não salva continua recusando antes dela. A segunda chamada a `sujeira` repete a consulta, coerente com a proteção contra escrita durante o gh.
- Guardas mudadas: 277, 282, 287, 302 e 304 com mutante cada; 285 (ref ausente) com M6. Todas com teste de comportamento do ramo de falha.
- Commits: dois, Conventional Commits em português, fix e test separados.

## Achados
- A1 (recomendado) tests/test_forge_copia.py:446 · o gh falso não confere `--head <branch>`: tirar `"--head", branch` de bin/forge-copia:279 deixa os 7 testes novos verdes (rodado). Risco real baixo (o is-ancestor ainda vale), mas o falso é mais frouxo que o script (checklist 12).
- A2 (recomendado) bin/forge-copia:297 · o caminho da worktree (`rev-list HEAD --not --remotes <sha>`) não tem teste com PR mesclado; os 7 testes novos usam só o clone.

## Verificações
- Testes do diff, à mão no head f31f5910: `python3 -m unittest tests.test_forge_copia` · Ran 111 tests, OK.
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-copia-limpar-pr-mesclado.json` · M1 a M7 morreram; `--cobertura --base 1bc33680`: as 6 linhas de guarda cobertas.
- ci: f31f5910ef1475df6e0798b71607867df7c0cb6f verde
- CI do head f31f5910 (run 46252433778, conclusão success): suíte partes 1 a 5, bateria (passos, verificações longas, python 3.14, pareceres), instalação e árvore já provada; catraca e catraca (conferência) verdes (run 46252433749).

## Parecer
Aprovado. A mudança faz o que a etapa pede, com a conferência restrita à branch remota apagada e ao PR do próprio repositório que contém o HEAD; os casos de recusa seguem cobertos por teste e mutante. A1 e A2 viram cartão depois do merge.
