---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-integra
commit: 21121a6d1b181b54eee3792a05590f88c0e679db
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (PR 1135, E14.1356, 1ª rodada)

Escopo: só o diff `origin/develop...21121a6d` (base 74aa8118): `bin/forge-check` (+19 linhas de código, dentro do H1), teste `JuncaoDeItemSelado`, spec `tests/mutantes/v048-grupo-a-integra.json`, M12 realinhado em `revisor-wt-e6a-3.json`, fragmento do changelog.

- ci: 21121a6d1b181b54eee3792a05590f88c0e679db verde

## Achados
- A1 (recomendado) tests/test_selo_e_entrega.py:2285 · `FORA_DO_878 ='...'` perdeu o espaço antes da string; mudança de formato fora do item. Volte o espaço.
- A2 (recomendado) tests/test_selo_e_entrega.py:2218 · o merge com conflito resolvido à mão passa (sonda S1 deste parecer) e não tem teste que fixe isso; grave a decisão num teste (conflito passa, parecer posto na resolução é recusado) para que nenhum aperto futuro a mude calado.
- A3 (recomendado) bin/forge-check:2860 · as partes `!= m.group(1)` (auto-merge) e `not ...startswith(PREFIXO_DE_PARECER)` da guarda não têm teste próprio; GJ-M1 troca a linha inteira e morre só pela outra branch. Um caso por parte fecharia.

## Sondas

## Parecer
Aprovado. `juncao_de_item_selado` faz o que o pedido pede: aceita, só com `parecer conferido` no Histórico, o merge cujo assunto é o do `git merge --no-edit` sobre a própria branch, de uma branch que é a `Branch:` de um brief selado (hash conferido por `briefs_selados`) com `Etapa: codigo`, e que não traz arquivo de parecer. As recusas anteriores ficam: o aceite do usuário (M9) é checado antes do novo `continue`; merge de outra branch, assunto editado, brief de outra etapa e chamada sem o pedido seguem "não conferido" (o padrão `caminho=None` mantém os outros chamadores como antes).

Verificadores rodados por mim (só o que o diff toca): `JuncaoDeItemSelado` e `EntregaConfereOMerge`, 13 testes OK; `bin/forge-mutante tests/mutantes/v048-grupo-a-integra.json`: GJ-M1 a GJ-M5 morreram; `--ids M12` em `revisor-wt-e6a-3.json`: morreu. Suíte inteira: CI verde no `commit:` (linha acima).

Ponto deixado aos revisores (merge com conflito resolvido à mão): **aceitável**. Sonda local (fora do repositório, sobre a classe `JuncaoDeItemSelado`): conflito em `bin/app`, resolvido à mão e fechado com `git commit --no-edit`; o assunto continua `Merge branch 'melhoria/item' into melhoria/x` e `merges_nao_conferidos` devolve `[]`. Motivo: o que a resolução põe fica na árvore do head, e o diff do PR contra a `develop` (que os três portões leem inteiro) mostra todo o conteúdo do head que difere da base; a resolução não esconde nada que entre. O que a regra protege (parecer e aceite só por caminho conferido) segue valendo na resolução: `trazidos` é `merge^1..merge`, que inclui o que a resolução mudou, e a mesma sonda com um `docs/reviews/z.md` acrescentado na resolução sai recusada ("merge não conferido" e "traz docs/reviews/z.md"). O que se perde é só a visão separada do que foi resolvido, o que é custo de leitura e não de controle; fica a recomendação A2 de fixar a decisão em teste.
