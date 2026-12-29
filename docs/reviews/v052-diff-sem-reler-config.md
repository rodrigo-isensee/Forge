---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-diff-sem-reler-config
commit: 5c01ebba7acf5275cf435b6d7b1e7695c333c857
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, comparação de commits pelo diff-tree, volta 1 (PR 1928)

## Parecer
Aprovado, para o PR inteiro neste head. Só um commit vale como ref, e o `ignore` do submódulo não muda a comparação em nenhuma das quatro leituras de `bin/forge-check` (`arquivos_da_entrega`, `mudancas_da_entrega`, `linhas_do_diff` e `commit_vale`).

- ci: 5c01ebba7acf5275cf435b6d7b1e7695c333c857 verde

afrouxamento real: não. A volta 1 só acrescenta recusa e só acrescenta o que conta: a ref que não é um commit é erro, e a troca de commit do submódulo aparece mesmo com `ignore`. Para branch, tag, sha e `HEAD`, a resposta é a mesma do head aprovado antes. O rótulo que a catraca pede vem de a entrega mudar `bin/forge-check`, que é um controle.

## O que foi conferido
- Delta lido: `git diff 281451ee6bdcea4662baedff70463ca174b14846 5c01ebba7acf5275cf435b6d7b1e7695c333c857`, dois commits, cinco arquivos: `bin/forge-check`, o fragmento do changelog, as duas specs de mutação e `tests/test_diff_entre_commits.py`. O resto do PR não mudou desde o review anterior.
- `so_um_commit`: usada nas três leituras que recebem a ref direto. `mudancas_da_entrega` não a repete porque chama antes `arquivos_da_entrega`, que recusa a mesma ref; o teste novo cobre as quatro.
- `SEM_IGNORAR_SUBMODULO`: presente nas quatro leituras, a mesma constante que a contagem do intervalo já usava.
- Comparação do head aprovado antes com este, no mesmo repositório temporário e com o git local: branch, `refs/heads/`, `origin/`, tag anotada, sha inteiro e curto, `HEAD`, `HEAD~0`, `HEAD@{0}`, `@`, `HEAD^{commit}`, `HEAD^{/texto}` e ref omitida dão lista, status, linhas, validade e classe iguais. Árvore, busca por mensagem (`:/texto`), intervalo, `x^!`, `x^@` e `--` são recusados.
- Uso legítimo das refs recusadas: nenhum achado. Lidos os pontos de `bin/forge-check`, `bin/forge-fechar` e `hooks/parecer.py` que chegam às quatro leituras: todos passam branch, sha ou `HEAD`, e a ajuda das opções `--ref` e `--head` pede branch ou commit. Nome de branch não pode ter `..`, pela regra do próprio git.
- `python3 -m unittest tests.test_diff_entre_commits tests.test_entrega_git_falha`: 52 testes, OK.
- Mutação: `tests/mutantes/v052-diff-sem-reler-config.json` e `tests/mutantes/v052-diff-sem-reler-config-2.json`, verdes no CI do `commit:`; cada linha de guarda mudada tem o seu mutante.
- Fragmento do changelog e texto do PR descrevem o comportamento novo, com critério de reversão.
