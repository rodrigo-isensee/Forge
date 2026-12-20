---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-paginar
commit: 057e27a93ec8a529ec29a6441be92c18f5f9067f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (vigiar-ci-paginar, E1.3122; parecer E1.3128)

Diff lido: `095fd8603..057e27a93` (2 commits, 4 arquivos; código de produção 27 linhas em `bin/forge-vigiar-ci`, dentro do teto H1, um comportamento só).

## Achados
- A1 (recomendado) tests/test_vigiar_ci.py:23 · o comentário diz que o gh imprime as páginas seguidas; o gh 2.106 lido aqui já as junta numa lista só (sonda com per_page=1: uma lista de 3 regras). O parser aceita as duas formas; ajuste o texto para "páginas seguidas ou já juntas".

## Parecer
Aprovado. O `gh_api(caminho, paginar=False)` acrescenta `--paginate` só no ruleset (`bin/forge-vigiar-ci:123`); a proteção clássica (objeto) segue no `json.loads` (`:130`). O `juntar_paginas` decodifica listas JSON seguidas pelo `raw_decode`, que sempre avança ou levanta `ValueError`: o laço termina. Fluxo vazio levanta e cai no `(rc, None)`; página que não é lista devolve None; os dois viram `fim=erro` código 2 no chamador, como antes.

Checklist (praticas.md, regras "leitura" que alcançam o diff):
- Nomes, tamanho, duplicação: função nova pequena e de um propósito; `ESPACOS` comentado; sem duplicação.
- Regras com ID e ADRs: leitura grátis do REST (`R-CUSTO`); sem `--no-verify` nem mudança em `tests/config.json`; fragmento em `changelog.d/` sem tocar o `CHANGELOG.md`.
- Segurança (comando montado): a lista de argumentos não passa pelo shell e o destino continua preso ao `DESTINO.fullmatch` antes da montagem; o mérito é do parecer do `security-engineer` (`R-SEGURANCA`), não refeito aqui.
- Falso do gh (item 12): casa o comando inteiro com `--paginate`; sem a flag o falso sai 99 e o teste reprova, então o falso não é mais frouxo que o script.

Afrouxamento: **não há afrouxamento real**. Cada entrada que a base dava por não lida (vazio, objeto, JSON quebrado) continua não lida no head; a mudança só soma contextos exigidos das páginas seguintes, o que deixa a espera mais estrita.

Ferramentas (citadas, sem refazer): CI do head verde, com `mutação (specs do diff) (tests/mutantes/v049-vigiar-ci-paginar.json)` pass (7 mutantes, um por linha de guarda do diff: junção, `--paginate` no ruleset e no comando, fluxo vazio, página fora da forma, fim do laço, proteção sem junção), a suíte em 10 partes, `instalação` e `catraca (conferência)` pass.

Rodado à mão (só o que o diff toca): `python3 -m unittest tests.test_vigiar_ci` no head, 45 testes OK; o teste novo do exigido só na 2.ª página com o `bin/forge-vigiar-ci` da base 095fd8603 reprova (failures=1), então ele prova o defeito. Sonda real, leitura REST grátis: `gh api --paginate 'repos/{owner}/{repo}/rules/branches/develop?per_page=1'` rc=0, 3 páginas que o `juntar_paginas` lê como 3 regras; e `exigidos_do_destino("develop")` do head lê `bateria`, `bateria (python 3.14)` e `catraca`. Probe do parser: `[1][2]` dá `[1, 2]`, `[1]x` dá ValueError, `[1]{}` dá None.

Critério de reversão presente no PR (reverter o `fix(vigiar-ci)` se o vigia der `fim=erro` com ruleset legível).

- ci: 057e27a93ec8a529ec29a6441be92c18f5f9067f verde
gh pr checks 1625 no head: tudo pass fora `bateria (espera parecer)`, pendente pelo parecer; os `skipping` são dos jobs de push na develop.
