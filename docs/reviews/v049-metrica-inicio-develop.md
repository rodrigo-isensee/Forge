---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: 4b487274ec5dda48431bddfea4d1614d65fbf2b0
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049, E1.2589 (PR 1564, `forge-contador --inicio`)

## Achados
- A1 (bloqueante) bin/forge-contador:24 · RAMO_FORA casa `release-` em qualquer ponto do nome: o PR 1375 (melhoria/v049-modelo-release-pre-requisitos, com fragmento) sai do --inicio (S1). Ancore no nome da release, por ex. `release-\d`, e teste um item com `release-` no meio do nome.
- A2 (recomendado) bin/forge-contador:141 · duas regras de "última marca" no mesmo arquivo: a nova (`--no-contains`) e `ultima_marca` (linha 86, `--merged`, devolve v0.45.5 na develop e alarga a janela do --por-dia, linha 182). Cartão: uma função só, com a regra 4.9.
- A3 (recomendado) bin/forge-contador:118 · guarda movida (`if any(nomes) else None`) sem mutante declarado; a sonda `if True else None` morre em SemChangelog.test_conta_merges_e_squashes_desde_a_marca. Declare-a numa spec do pedido.
- A4 (recomendado) docs/kanban/metrica-inicio-develop.md:78 · pendente: cortes declarados no PR sem cartão: t0 pelo quadro (1.1), squash pelo `gh pr view` (4.4), marca `t0=reinicio` (4.3), `voltas=n` (4.1), complemento no status e a anotação em melhorias.md (seção 5).
- A5 (recomendado) tests/test_forge_contador.py:580 · o teste diz cobrir 4.3 (branch reaberta), mas só faz dois commits num PR; modele o PR fechado e o 2.º PR da mesma branch, ou tire o 4.3 do comentário.

## Sondas
- S1 · `bin/forge-contador --inicio --ref 9ea930c4` (merge do PR 1375, que traz changelog.d/v049-modelo-release-pre-requisitos.md) · espera: `inicio: #1375 <m> min` e 1 item · obtido: `inicio-develop: 0 itens, valores:, nao-medidos=0, desde v0.49.5, t0 commit, divergencia: 0 itens e 1 fragmentos`

## Parecer
Reprovado por A1, defeito provado na história real (`R-REVIEW`): um item de verdade some da medida. O resto está fiel à especificação.

- Fidelidade (seções 1, 2 e 5): reproduzi no repositório os números da seção 3. `--ref e0218fbe` (develop com o PR 1541, último da 0.50.0): `22 itens, P50 194 min, P85 597 min, desde v0.49.9`. `--ref origin/develop`: os 14 valores da 0.50.1 iguais à tabela, mais o #1558 que entrou depois. `--ref v0.50.0^2`: `#1551 não medido (207 commits, história alheia)`. Os quantis usam `statistics.quantiles(n=20, inclusive)`, com q[9] = P50 e q[16] = P85, certos.
- Casos de borda da seção 4: 4.2, 4.5, 4.6, 4.7, 4.8 e 4.9 têm teste por asserção. O 4.1 está coberto, e o 4.3 só em parte (A5). O 4.4 sai sempre `não medido`, porque a ferramenta não usa rede; a especificação aceita isso sem `gh`, e o corte está declarado no PR (A4). Na janela 4.9, `--no-contains` acha a marca da homolog fora da first-parent; a divergência contra os fragmentos aparece no resumo, e foi ela que denunciou o A1.
- Tamanho (H1): 80 linhas somadas e 5 tiradas em `bin/forge-contador`, das quais 4 são de docstring, ou seja 76 de código, abaixo das 150. É um comportamento só (a opção `--inicio`); a extração de `fragmentos()` não muda o comportamento.
- Mutante da guarda "com changelog.d/ conta fragmentos" (`tests/mutantes/v0480-contador-versao-4.json`, `bin/forge-contador:106`): o realinhamento está certo. A guarda `if any(nomes):` da base virou `if frag is not None:` em `entregues`, e o `de` aponta para a linha nova, que é única no arquivo. Rodei o mutante à mão: `FAILED (failures=1)` em `SemChangelog.test_conta_merges_e_squashes_desde_a_marca`, e sem mutante `OK`. O job do CI `mutação (specs do diff) (tests/mutantes/v0480-contador-versao-4.json)` passou. A guarda movida para a linha 118 ficou sem spec (A3).
- PQ-5 do autor: rodei de novo o `forge-check entrega` do brief 1332. Deu rc=1, e as únicas linhas fora são `escopo: fora do declarado no brief` das três specs `tests/mutantes/v049-metrica-inicio-develop{,-2,-3}.json`. Escopo do resto, mutação e pronto estão verdes no head 4b48727. É só a lacuna do gerador: a spec de mutante do pedido é anexo obrigatório de guarda nova e deveria entrar como anexo implícito, igual ao fragmento do changelog.
- `ultima_marca` devolve v0.45.5 na develop, mas isso não afeta o `--inicio`, que calcula a marca com `--no-contains` (linha 141). Também não afeta a linha da versão no Forge, porque `entregues` conta os fragmentos e só cai em `ultima_marca` sem `changelog.d/`. O efeito real é no `--por-dia` sem `--desde` (linha 182), que é anterior a este PR e fica fora do escopo (A2, cartão).
- Mutantes do pedido: a rodada local de `bin/forge-mutante` foi recusada pela carga da máquina (load1/nproc acima de 0.75). Cito o CI: os 4 jobs `mutação (specs do diff)` estão verdes no head.

- ci: 4b487274ec5dda48431bddfea4d1614d65fbf2b0 verde
Os checks do run 49878372165 estão verdes, fora `bateria (espera parecer)`, que aguarda o parecer.
