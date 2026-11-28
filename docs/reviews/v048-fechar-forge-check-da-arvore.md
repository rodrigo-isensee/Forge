---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-forge-check-da-arvore
commit: 6037cc12839f35df2152cb628472413986cd087f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · FECHAR-USA-FORGE-CHECK-DA-ARVORE (E14.108)

1ª rodada completa no head 6037cc12 (Base-sha 0885e4f8, um commit: `fix(fechar): usa o forge-check da própria árvore fora do modo de teste (v048 E14.105)`).

- ci: 6037cc12839f35df2152cb628472413986cd087f verde

## Achados
- A1 (recomendado) bin/forge-fechar:470 · o `|| printf '%s' "$check"` (check fora do PATH) não tem teste nem mutante; só muda o texto do log, mas é linha com `||` no diff: um caso com PATH sem forge-check fixaria a linha `forge-check usado: forge-check`.
- A2 (recomendado) tests/test_fechar_check_da_arvore.py:20 · a classe toma `setUp`, `git`, `chamadas` e `tearDown` de `test_fechar.Fechar` por atribuição; mudança no setUp de lá quebra este arquivo sem aviso. Um mixin ou função de ambiente compartilhada em `test_fechar` deixaria o contrato explícito.

## Parecer
**Aprovado** no meu portão (código, testes, commit). O diff faz o que E14.105 pede, nada além: fora do modo de teste, `check` passa a ser `${eu%/*}/forge-check` quando é arquivo e executável, e o do PATH só sem ele (bin/forge-fechar:260-261); o modo de teste (:247-248) não muda; a linha `forge-check usado:` (:470) sai no log depois dos registradores, e o 1c (:1529) já usava `$(dirname "$eu")/forge-check`, então o script fica coerente com ele mesmo.

Tamanho (H1): 4 linhas de código, um comportamento. Commit único em Conventional Commits, com a etapa; fragmento `changelog.d/` presente.

Testes: os 5 casos cobrem ao lado executável, ao lado sem `+x`, ao lado pasta, sem ao lado e modo de teste; o falso de `forge-check` anota a marca e o teste confere quem foi chamado, não só o texto do log. Rodei `python3 -m unittest tests.test_fechar_check_da_arvore`: 5 OK. Rodei `bin/forge-mutante --processos 1 tests/mutantes/v048-fechar-forge-check-da-arvore.json`: FCA-M1, M2 e M3 `morreu · bin/forge-fechar:261`, rc 0.

Cobertura: `bin/forge-mutante --cobertura --base 0885e4f8…` imprime `não coberto: bin/forge-fechar` com rc 0. É o comportamento documentado da ferramenta (bin/forge-mutante:47-49 e :879-880): arquivo shell sai sempre `não coberto`, por arquivo, porque a cobertura só analisa condição Python; a lista de guardas do shell é manual. Conferida à mão: a guarda nova da :261 tem os três mutantes (if inteiro, sem `-x`, sem `-f`); o `||` da :470 fica no A1.

Segurança: o parecer da segurança no mesmo head (docs/security/v048-fechar-forge-check-da-arvore.md, commit 790c112) está reprovado, com A1-A3 bloqueantes (blob do ao lado sem conferência contra a origin/develop, link do próprio script, ao lado que é link) e sondas S1-S3. Cito sem refazer (`R-SEGURANCA`); a correção volta ao autor e muda a :245/:261, o que reabre este portão pelo `forge-check parecer delta`.

CI: run 46194283019 (CI) e 46194282893 (Catraca) do 6037cc12 concluídos em `success`, com todas as partes da suíte verdes.
