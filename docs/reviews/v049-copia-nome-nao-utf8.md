---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-nome-nao-utf8
commit: 4f8133582bcb1f8cb1da6bf52e098681cc1f2a73
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.970, PR 1321, cartão F2 COPIA-LIMPAR-NOME-NAO-UTF8)

- ci: 4f8133582bcb1f8cb1da6bf52e098681cc1f2a73 verde

## Escopo lido
Diff `d818a600..4f813358`: `bin/forge-copia` (7 linhas de código, arquivo de controle), `tests/test_forge_copia.py` (classe `NomeNaoUtf8`), `tests/mutantes/v049-copia-utf8.json` (novo), `tests/mutantes/v049-copia-limpar-clone-d2.json` (âncora da guarda do gerado movida), `changelog.d/v049-copia-nome-nao-utf8.md`. Dentro do teto H1, um comportamento só.

## Conferência
- O `ler` decodifica com `surrogateescape`: o byte não UTF-8 vira substituto `\udc80`..`\udcff` e volta igual ao ser passado ao `git` como argumento (o Python codifica argv com o mesmo tratador); antes, o `UnicodeDecodeError` derrubava o comando.
- A limpeza nunca apaga cópia com arquivo estranho: a entrada do `status -z` com nome não UTF-8 não passa pelo filtro do `gerado` (`bin/forge-copia:352` recusa qualquer substituto, mesmo `!!` no `__pycache__`), então a cópia fica com rc 2. Falha fechada, nada afrouxa: o único filtro que libera entrada ficou mais estrito.
- O nome cru nunca vai ao terminal: `sys.stdout.reconfigure(errors="backslashreplace")` em `bin/forge-copia:810`; o `stderr` do Python já usa `backslashreplace` por padrão, e as mensagens do `varrer` usam `!r`.
- Testes de comportamento cobrem limpar, `--seco`, `.pyc` de nome não UTF-8 nos dois tipos de cópia (worktree e clone D2), nome com quebra de linha, cópia limpa que sai e os dois casos do `varrer`; nenhum lê o texto da fonte.
- Rodados aqui, com `FORGE_SUITE_PROCS=1`: `tests.test_forge_copia.NomeNaoUtf8` e `Limpar.test_o_que_nao_e_bytecode_ignorado_no_pycache_fica`, 8 testes OK. `bin/forge-mutante tests/mutantes/v049-copia-utf8.json`: as três guardas morreram (`bin/forge-copia:352`, `:303`, `:810`); `tests/mutantes/v049-copia-limpar-clone-d2.json`: as seis morreram, com a âncora nova da guarda do gerado.
- CI do head (`gh pr checks 1321`): todos os checks verdes, instalação de ponta a ponta inclusa, fora `bateria (espera parecer)`, que espera os pareceres.
- Commits: dois, Conventional Commits em português, coerentes (correção e reancoragem do mutante).

## Parecer
Aprovado no head 4f813358. A correção é mínima, falha fechada e coberta por teste de comportamento e por mutante em cada guarda mudada.
