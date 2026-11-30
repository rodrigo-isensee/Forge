---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prova-do-pr-certo
commit: 42dc130ef100df5ed4624b03f88b24b85619942d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (#1063, entrega confere que a prova é do PR certo, revalidação da volta 1, E14.778)

Revalidação (H3): li só o delta da volta 1, `13842607..42dc130e`. São 4 commits (d140a0cf, 6b075f9c, 1fde7f7e, 42dc130e) e o domínio do `forge-check parecer delta` tem 8 arquivos: `bin/forge-check` +30 -19, os dois `pronto.md` das stacks, as três specs de mutante, `tests/test_meta85_entrega.py` e o fragmento do changelog. Quem revisa é outra instância do mesmo papel; a 1ª rodada foi reprovada (A1).

## Delta lido
- A1 da 1ª rodada (resolvido) · `bin/forge-check:3755`: `provas_da_entrega` agora recebe `specs_da_branch(raiz, head, base_sha)`, que lê `base_sha...head` e não o delta do `--desde`. As sondas S1 (da review e da segurança) e S2 (da segurança) viraram os testes `test_volta_le_as_specs_da_branch_inteira` (log certo na volta, rc=0) e `test_volta_sem_a_linha_do_mutante_reprova` (sem a linha, rc=1). O EP2-M1 troca `base_sha` por `de` e morre.
- A2 da segurança (`spec=<sha256>`, coberto) · `bin/forge-check:3839-3848`: cada spec da branch precisa aparecer no log pelo sha256 do blob no head. É o mesmo hash que `bin/forge-mutante:1041` imprime, calculado sobre os bytes do arquivo. O `só os ids:` (`bin/forge-mutante:1156`, começo de linha) reprova. Os testes cobrem quatro casos: spec antiga, outra spec do mesmo pedido, só a spec alheia rodada e duas linhas de pedidos diferentes passando.
- Isenção do `or ()` · `bin/forge-check:3783`: procede. A 1.ª leitura (`arquivos_da_entrega(raiz, head, base_sha, valido)`, linha 3630) roda o mesmo `git diff base...head` antes de cortar pelo `--desde`. Se esse git falha, a entrega já reprova por `falhas` ("diff da entrega"). Na 2.ª leitura, a falha só aconteceria isolada, e nenhum teste consegue provocar isso.
- Stacks (A2 da 1ª rodada, resolvido) · `stacks/python/pronto.md:36` e `stacks/node-react/pronto.md:38`: a frase nova diz que o pronto precisa mostrar testes rodados e que a mutação precisa da linha `forge-mutante: pedido= rev=` com o `spec=<sha256>` de cada spec da branch, rodada inteira. Bate com o código.
- M4 da `v0479-meta85-forge-check.json` e EP-M4: só acompanham o nome novo (`pedidos` passou a `specs`); guarda e teste continuam os mesmos.
- Guardas do delta: 4 linhas mudadas e 4 mutantes declarados em `v048-entrega-prova-do-pr-certo-2.json` (EP2-M1 a EP2-M4). Eu mesmo rodei `bin/forge-mutante tests/mutantes/v048-entrega-prova-do-pr-certo-2.json` no 42dc130e: os 4 morreram. `python3 -m unittest tests.test_meta85_entrega`: 29 testes, OK.
- Tamanho (H1): o delta tem cerca de 30 linhas de código e um comportamento. Os commits seguem Conventional Commits em português e citam a etapa, e o fragmento ganhou a entrada da volta.
- ci: 42dc130ef100df5ed4624b03f88b24b85619942d verde

## Parecer
Aprovado. O A1 está corrigido e provado por teste nos dois sentidos. O `spec=<sha256>` e a recusa da rodada parcial apertam a prova sem quebrar o log real do `forge-mutante`, que, no mesmo head, imprime a linha no formato conferido. O A2 da 1ª rodada foi resolvido nesta volta e não vira cartão.
