---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-furos-link
commit: 66349a65bfb04d805900835f848709c5ff9a844c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (PR 1278, hook-furos-link)

Etapa E1.880, revalidação da volta 1 do E1.849 no head 66349a65. A 1ª rodada (E1.874, aprovada no head 1b75dc9b) leu o diff `6783ca1b..1b75dc9b`: o trecho do dono em `hooks/conformidade.py`, o teste do ataque e a correção E1.849.

- ci: 66349a65bfb04d805900835f848709c5ff9a844c verde
- delta lido: `forge-check parecer delta docs/reviews/v049-hook-furos-link.md`, intervalo `1b75dc9b..66349a65`. Commits do autor: 47865a99 (três fixtures) e 66349a65 (spec de mutantes). No domínio, só `tests/`: `tests/hooks/conformidade/gitcomum-v3-fora-do-git-fisico-bloqueia.json`, `gitcomum-v3-link-simbolico-destino-rev-parse-bloqueia.json`, `gitcomum-v3-link-simbolico-sufixo-bloqueia.json` e `tests/mutantes/v048-git-objetos-vazios-2.json`. `hooks/` e `bin/` não mudam. Os pareceres de QA e segurança do intervalo entram só como documentos e não foram relidos. Critério: o mesmo da 1ª rodada, sem `critério mudou:`.

O CI do head é o run 47906439030, `success`: as 10 partes da suíte, a instalação, as verificações longas e a `bateria (pareceres)` estão verdes. O Catraca (47906438844) também está verde. O head remoto atual, 81491fd5, só soma o parecer da segurança.

## Parecer
**Aprovado no head 66349a65.** Os dois recomendados da 1ª rodada estão resolvidos.

**A1, link físico fora do git.** `gitcomum-v3-fora-do-git-fisico-bloqueia` prende a recusa que a sonda da 1ª rodada mostrou. Com o cwd fora de qualquer cópia, `ln "$(git rev-parse --git-dir)"/HEA? h` dá rc=2 pela falha fechada. Ela é o par físico de `gitcomum-v3-fora-do-git-libera` e passa em `test_hook_git_comum`.

**Fixtures `ln -s`.** As duas fixtures movem para o link simbólico a prova das guardas de opção do `ln` (`hooks/conformidade.py:2409`) e do corte `caminhos[:-1]` (`:2411`). O link físico a HEAD não provava essas guardas, porque já cai pela recusa da E1.689. Rodei os três mutantes delas em `tests/mutantes/v046-conformidade-caminho-git-4.json` e `-5.json`, com 1 processo. Em `--rev 1b75dc9b`, sem as fixtures, os três sobreviveram. No head 66349a65, os três morreram. Isso prova que a morte vem das fixtures novas.

**Equivalentes de `tests/mutantes/v048-git-objetos-vazios-2.json`.** A declaração das guardas `hooks/conformidade.py:2356` e `:2446` se sustenta e não esconde guarda sem teste. Em `:2351`, `generico` é uma tupla de um item. Para toda entrada, inclusive `None`, `x in (g,)` vale o mesmo que `x == g`. As duas trocas declaradas não mudam o comportamento. A guarda real de cada linha segue com mutante vivo:
- em `tests/mutantes/v046-conformidade-caminho-git-4.json`, a remoção do `x[1] in generico` e do `i in livres` em `:2356` morreu;
- em `-5.json`, a remoção do `x[1] not in generico` e a troca dele por `True` em `:2446` morreram.

Os dois testes citados existem (`tests/test_doutor_objetos_vazios.py:94` e `:121`) e passam. O `forge-mutante` da spec v048 saiu com rc=0. Antes ele dava controle vermelho; agora as duas linhas saem `equivalente` e os outros quatro mutantes morreram.

Testes que o delta toca, rodados um por vez: `test_hook_git_comum` (OK, fixtures `gitcomum-*`) e os dois testes de `AgenteBarrado` (OK).
