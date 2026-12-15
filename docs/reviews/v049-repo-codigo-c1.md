---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-c1
commit: 04269e5c040591e68a6f17c9e86bd6bf03c71946
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2430, revalidação do PR 1533, volta E1.2380)

## Parecer
Aprovado no 04269e5c. Revalidação: li só o delta de `forge-check parecer delta docs/reviews/v049-repo-codigo-c1.md` (intervalo d2f05a7a..04269e5c, sem o que veio da base). O merge da develop b0f3e443 está fora do delta; o `citacoes_do_brief_de_volta` que aparece no diff do bin/forge-check já está na origin/develop (bin/forge-check:10362 dela) e não foi revisto.

Delta lido: bin/forge-check (veredito_do_parecer, base_do_delta_em_dia, repo_de_codigo, parecer_delta, revalida_do_parecer), changelog.d/v049-repo-codigo-c1.md, tests/test_parecer_delta.py, tests/mutantes/v049-repo-codigo-c1-2.json e -3.json, e as 4 specs antigas realinhadas (v047-forge-check-fc2-2, v0479-meta85-forge-check-5, -6, -7), com a mesma troca sobre a linha nova.

A1 da 1.ª rodada (recomendado), fechado: a `--raiz` dos documentos vira `docs` (bin/forge-check:5036) e o modo de dois repositórios é a raiz do código diferente dela por realpath. Nesse modo nenhum teste do QA é dispensado (5052; falha fechada, dita no changelog e no PR) e o aceite de `riscos-aceitos` é lido do disco da `--raiz` (2527), nunca do repositório do código. Com um repositório só, `docs` é None e o caminho antigo fica igual. Os achados A2 (sem fetch, 5054 e o aviso antes do `git fetch`) e A3 (byte nulo, rc 3, 5002) da segurança: o mérito de segurança é do security-engineer; aqui, só que o código é pequeno, legível e testado.

Divergência do autor (AQ-5 no repositório do código, bin/forge-check:2535): aceito. O `commit:` do parecer é um sha do repositório do código; na `--raiz` dos documentos ele não existe e o `commit_de_pareceres_paralelos` devolveria None na primeira linha (1033), sem checar nada. No repositório do código ela só barra (devolve motivo ou None, nunca libera o que outra checagem barrou), então lá é o mais estrito dos dois.

Tamanho: cerca de 20 linhas de código no delta, um comportamento (a separação das duas raízes), dentro do teto H1.

Testes: classe `DoisRepositorios` com 5 testes, um por sonda (S1, S2, S3) mais o aceite que vale e o byte nulo; `python3 -m unittest tests.test_parecer_delta` no head: 17 testes, OK. Mutantes: um por linha de guarda (RCC9 a RCC19), âncoras únicas no bin/forge-check (conferi com grep), mortos no CI (jobs "mutação (specs do diff)" das 7 specs, verdes).

- ci: 04269e5c040591e68a6f17c9e86bd6bf03c71946 verde
