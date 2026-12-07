---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-sem-filtros-neutro
commit: abe8a4020ce09fbd98039b67eda1dbdf0c242806
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (PR 1292, leituras do git sem textconv nem filtro clean da cópia, E1.815)

1.ª rodada. Diff contra a `develop` (Base-sha 5cfc55f1) no head abe8a402: código em `bin/forge-check` (+7/-2) e `bin/forge_pareceres.py` (+12/-4), dentro do teto H1, um comportamento só (as leituras do git não rodam programa da config da cópia). O resto: `tests/apoio_git_armadilha.py`, testes, specs de mutante e o fragmento do changelog.

- ci: abe8a4020ce09fbd98039b67eda1dbdf0c242806 verde
- run CI 47843441299, `headSha` igual ao commit, todos os jobs `success` (suíte 10/10, instalação, teto de pulados, baterias); o descendente 71936a9d só acrescenta `docs/security/v049-git-sem-filtros-neutro.md`

## Achados
- A1 (recomendado) bin/forge_pareceres.py:25 · `FILTROS_DA_COPIA` repete à mão a ERE do `GIT_FILTRO` de bin/forge-check:609 (sem o merge driver); duas fontes da mesma lista podem divergir na próxima chave. Cartão: fonte única ou teste que compara as duas

## Parecer
Aprovado.

1. Faz o que o cartão pede: `GIT_FILTRO` passa a zerar `diff.<x>.textconv` (vazio dá erro em vez de rodar o programa, falha fechada), e o `git()` põe `--no-textconv` logo depois de `diff`, `log` e `show` quando o subcomando é o 1.º argumento, então a leitura segue certa. Chamadas com opção global antes do subcomando (`--literal-pathspecs`, linhas 787, 1241 e 1605) já passam `--no-textconv` explícito; a duplicata nas demais é inócua.
2. `git_lido`: lê as chaves de filtro e de textconv da config da cópia com o mesmo `SEM_CONFIG_DA_COPIA` e as zera por `--config-env`; leitura com código acima de 1 dá (128, "") sem rodar o comando. Os chamadores (`remote get-url`, `cat-file`, `ls-remote`, `fetch`) não usam `diff`, `log` nem `show`, então o textconv zerado não quebra nenhum deles.
3. Testes de comportamento contra repositório real com o programa do atacante (marca em arquivo), nos dois lugares do atributo (`.gitattributes` e `info/attributes`), mais o ramo de falha da leitura com um `git` falso. O falso posicional de `tests/test_fechar_corte.py` pula o `--no-textconv` pelo nome exato, a mesma regra do `git()` (item 12 do checklist).
4. Guardas mudadas: um mutante por linha em `tests/mutantes/v049-git-sem-filtros-neutro.json` (bin/forge-check:609 e 656; bin/forge_pareceres.py:25, 342 e 344); as specs antigas de `tests/mutantes/v0481-f1p2-c2b-4.json` e `tests/mutantes/v049-git-lido-config-neutra.json` foram realinhadas ao texto novo.
5. Quatro commits em Conventional Commits em português (conserto, sonda, mutante, apoio e specs); fragmento `changelog.d/v049-git-sem-filtros-neutro.md` presente.

Rodei à mão na cópia de revisão: `tests.test_git_neutro.TextconvECleanDaCopia`, `tests.test_forge_pareceres.GitLidoSemFiltros`, `GitLidoConfigNeutra` e `tests.test_fechar_corte`, 43 testes OK. `bin/forge-mutante tests/mutantes/v049-git-sem-filtros-neutro.json` matou os seis mutantes da spec; `--cobertura --base 5cfc55f1` dá as linhas 656, 342 e 344 cobertas; `--conferir` confere os trechos no lugar. Não rodei a suíte completa: o CI do head basta.
