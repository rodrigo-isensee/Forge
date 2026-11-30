---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-release-0-48-3
commit: fb32b8457f54a9d5d97c2bb9bc15e22817fcc4ee
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048, marca da 0.48.3 (E14.706)

Primeira rodada no head fb32b845 do PR #1046. O diff é `b8a052cd..fb32b845`, um commit e 26 arquivos. Li só o código, numa cópia própria criada pelo `forge-copia --revisao`.

## CI
- ci: fb32b8457f54a9d5d97c2bb9bc15e22817fcc4ee verde

Run 46398162477 (headSha fb32b845, `success`): suíte 1/5 a 5/5, bateria (passos, verificações longas, python 3.14), instalação, teto de pulados, catraca (conferência) e árvore já provada, todos verdes. `gh pr checks 1046` deu rc=0. Não rerrodei a suíte (G3).

## Marca
- Versão: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.2 para 0.48.3, uma subida de patch como nas marcas anteriores. O CHANGELOG abre `## [0.48.3] - 2026-11-30` logo abaixo de `[Não publicado]`, e as duas versões batem.
- Fragmentos: os 23 `changelog.d/v048-*.md` apagados trazem 2 entradas em Adicionado, 5 em Alterado e 16 em Corrigido. Comparei linha por linha, com `grep -xF` de cada entrada contra o CHANGELOG, e as 23 estão lá. A seção tem 23 itens, nada a mais. Em `changelog.d/` sobra só o `README.md`, e `bin/forge-changelog conferir-release` dá `ok: changelog.d/ sem fragmentos pendentes`.
- Leva: `git log --first-parent --merges c0bd2930..b8a052cd` traz 24 merges. São os 23 PRs do corpo, na mesma ordem, mais o #1023, que é a própria marca da 0.48.2. Não falta item nem sobra.

## Medidas do corpo do PR
- Regras afrouxadas: dos 23 PRs, os 9 com o rótulo `afrouxa-regra` são #1011, #1015, #1020, #1031, #1032, #1036, #1039, #1040 e #1041, conferidos por `gh pr list --label afrouxa-regra`, e batem com o corpo. A marca não afrouxa nada.
- Pesos: `scripts/pesos-do-ci.py --repo <dono/repo> --conferir` dá rc=0 e `tests/pesos-d4.json` não muda (último commit em 27/11), como o corpo diz.
- `teto: excedido, 78 linhas` tem motivo de marca (CHANGELOG e fragmentos apagados, todos de itens já revisados), e 78 bate com o diff (30 inserções e 48 remoções).
- Placar de mutação e `forge-check decisoes`: são medidas informativas e não portão. Não as reproduzi, porque o placar passou do teto de 160 s na minha chamada. Cito a saída do autor.

## Parecer
Aprovado. As versões batem, os 23 fragmentos foram juntados ao CHANGELOG sem perda e apagados, e a lista de PRs e a de regras afrouxadas do corpo conferem com o git e com os rótulos. O CI do head está verde.

O PR já estava `MERGED` na `develop` (d2e949a4, 30/11 10:39 UTC) quando este parecer foi gravado. O merge veio antes dos pareceres da classe. Registro o fato aqui, e ele fica com o Jarvis.
