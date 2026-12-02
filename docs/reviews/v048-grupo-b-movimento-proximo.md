---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: 7e686a1f87ea44f78764810469510399c4960c0b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, grupo B (PR 1136), volta 2, só o delta

E14.1455. Delta lido: `forge-check parecer delta` → `c43227bc..7e686a1f`, 1 commit de código (7e686a1f), 2 arquivos: `docs/regras/R-DECISAO.md` (1 linha) e `tests/test_sobreposicao_quadro.py` (+6). O resto do PR não é relido (fechado no parecer da volta 1, f380d2bb).

- ci: 7e686a1f87ea44f78764810469510399c4960c0b verde
- `gh pr checks 1136` → rc=0, run 46949826212 no headSha 7e686a1f: 21 pass, 5 skipping (jobs só de push na develop e a cobertura informativa)
- testes afetados no head: `python3 -m unittest tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios tests.test_sobreposicao_quadro.RegrasEmTexto.test_painel_do_dono_mantem_um_comando_um_efeito` → 2 OK
- teste novo falha antes: no c43227bc, a seção do painel de `R-DECISAO.md` tem 0 ocorrências de `um comando, um efeito`, então o `assertIn` cairia ali
- sem guarda de código no delta: nenhum mutante a declarar

## Parecer
Aprovado. **A1 da volta 1 fechado.** `R-DECISAO.md:38` volta a ter `um comando, um efeito` em minúsculas, e o invariante de `tests/config.json:734` passa. A frase mudou de "Um comando, um efeito, sem segredo" para "Sem segredo, um comando, um efeito": são as mesmas três restrições do campo `comando:` (um comando, um efeito, sem segredo), só em outra ordem, então o sentido fica o mesmo. A ordem nova evita os três orçamentos de texto que a forma da develop ("Comando: um comando, ...") estoura, como o commit explica. Eu tinha pedido para não mexer no resto da frase. A ordem nova tem motivo escrito e não muda a regra, então aceito.

**Sonda S1.** Ela entrou como `test_painel_do_dono_mantem_um_comando_um_efeito`. O teste confere o trecho só dentro da seção do painel, o que é mais estreito que o invariante global: se o trecho continuar em outra parte do arquivo mas sair do painel, o teste pega.
