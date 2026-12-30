---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 460731eaa677d09f62fd7575ae3b0ee198856bfa
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o hook de parecer lê o remoto pelo git comum (PR 1986, volta 3)

## Delta lido
`forge-check parecer delta docs/reviews/v052-hook-git-limpo.md`, intervalo fa9f8e86566c..460731eaa677: no domínio, só `tests/test_hook_promocao_sai_do_rascunho.py`, com uma linha a menos.

## Parecer
Aprovado, sem achado. O que a volta 2 aprovou segue valendo.

- Linha retirada: criava o atalho `.gitconfig` na pasta pessoal de brinquedo. A base passou a criar o mesmo atalho, com o mesmo destino, no preparo herdado (`tests/test_promover_homolog.py:96`), que roda antes; criá-lo de novo falharia por já existir. O hook do teste segue lendo a mesma configuração, e nenhum caso nem asserção mudou.
- Código do hook: `hooks/parecer.py` e `bin/forge_pareceres.py` são iguais aos do commit aprovado (`git diff` sem saída para os dois).
- Merge da base (07b68d811): refeito com `git merge-tree` entre 3872ef5d0 e d46c45dae, sem conflito, dá a mesma árvore do commit, 45554fae2a8b. Não traz nada além da `develop`.
- Os outros três commits do intervalo só mudam os pareceres deste PR em `docs/`.

- afrouxamento real: não

Motivo: o delta só tira um preparo de teste repetido; nenhum controle, caso de teste ou mutante mudou desde o aprovado.

- ci: 460731eaa677d09f62fd7575ae3b0ee198856bfa verde

Pendentes no CI só os dois que esperam o parecer e o rótulo.

Rodado aqui: `python3 -m unittest -v tests.test_hook_promocao_sai_do_rascunho`, 31 testes, OK. A suíte e a mutação são as do CI.
