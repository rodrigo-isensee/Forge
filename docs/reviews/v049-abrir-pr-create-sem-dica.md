---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-create-sem-dica
commit: b9dab0b55245ad6d304f228d7f1112b037222324
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (GH-DICA-EVENT-LISTEN, parte bin/forge-abrir-pr; E1.1125, PR 1355)

- ci: b9dab0b55245ad6d304f228d7f1112b037222324 verde

## Escopo lido
Diff `7f062093..b9dab0b5`, um commit: `bin/forge-abrir-pr` (4 linhas na chamada do `gh pr create`), `bin/forge-testes` (o módulo novo no fim da tupla `FORGE_CHECK`), `tests/test_abrir_pr_create_sem_dica.py` (4 ataques), `tests/mutantes/v049-abrir-pr-create-sem-dica.json` (4 guardas em `bin/forge-abrir-pr:256` a `:259`) e o fragmento `changelog.d/v049-abrir-pr-create-sem-dica.md`. Código: 5 linhas, dentro do teto (H1).

## Verificações
- **A URL nunca se perde.** `print(r.stdout, end="")` vem antes do `if r.returncode`, então o stdout do `gh` sai nos dois ramos; o teste do rc 0 confere `URL + "\n"` no stdout, e o mutante que tira o repasse (`bin/forge-abrir-pr:257`) morreu.
- **rc 0:** o stderr é descartado inteiro, sem filtro de texto (decisão do PR, atenção d do lote). Não esconde erro: com `--title` e `--body-file -` o `gh` não pergunta nada, e o remoto e o conflito já são conferidos antes (`conferir_remoto`, `conferir_conflito`); o que sobra no stderr do sucesso são avisos do `gh` (a dica, "uncommitted changes"), sem efeito no PR criado. O PR traz o critério de reversão.
- **rc diferente de 0:** `r.stderr` sai inteiro no stderr, depois a linha `o gh pr create saiu com <n>`, e o script sai 1 sem o aviso de rascunho; os mutantes que calam o stderr (`:259`) e anulam o `if` (`:258`) morreram.
- **`bin/forge-testes`:** o módulo importa `test_forge_abrir_pr`, que chama o `forge-check`; `tests.test_testes_tocados.MapaDoForgeCheck` verde na cópia (3 testes).
- **Mutantes:** o log do autor (`$TMPDIR/forge-mutantes-v049-melhoria-v049-abrir-pr-create-sem-dica-tech-lead.log`) traz `rev=b9dab0b5`, as 4 guardas mortas e `rc_mutante=0`, `rc_cobertura=0`, `rc_conferir=0`; a linha final `rc=0` foi acrescentada à mão. Rodei de novo na minha cópia, no mesmo head: `bin/forge-mutante tests/mutantes/v049-abrir-pr-create-sem-dica.json` deu as 4 guardas `morreu` (`bin/forge-abrir-pr:256` a `:259`) com rc 0, e `--cobertura --base 7f062093` rc 0. O log reflete a rodada real.
- **Testes do delta:** `python3 -m unittest tests.test_abrir_pr_create_sem_dica` com `FORGE_SUITE_PROCS=1`: 4 testes, OK.
- **Afrouxa regra?** Não. Nenhum invariante de `tests/config.json`, regra com ID, hook ou catraca foi tocado; as conferências antes do `gh pr create` ficam iguais e o erro do `gh` segue inteiro com rc 1.
- **Commit:** Conventional Commits em português, com o fragmento de changelog e sem tocar o `CHANGELOG.md`.

## Achados
- A1 (recomendado) tests/test_abrir_pr_create_sem_dica.py:45 · o teste do rc 1 confere o erro e a linha do código no stderr, mas não a ordem pedida (erro antes de `saiu com <n>`); trocar as duas linhas do script passa verde. Comparar os índices das duas ocorrências em `r.stderr`.

## Parecer
Aprovado. As 4 linhas fazem o que o cartão pede: a URL segue sempre, a dica do `gh event listen` some no rc 0 e o erro do `gh` sai inteiro com o código no rc diferente de 0. Mutantes conferidos por rodada própria; CI do head verde.
