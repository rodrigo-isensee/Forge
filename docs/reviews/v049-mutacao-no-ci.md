---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: a8be3edfd58d98d2c70436b8aff456b076b0a958
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1933, PR 1447, revalidação depois da volta E1.1925)

Head conferido: `gh pr view 1447 --json headRefOid` = a8be3edfd58d98d2c70436b8aff456b076b0a958, sem commit depois do revisado.

- ci: a8be3edfd58d98d2c70436b8aff456b076b0a958 verde (run 49174805860; todos em pass, fora `bateria (espera parecer)`, pendente por desenho)
- contagem: 0 bloqueante, 1 recomendado
- delta lido: `forge-check parecer delta docs/reviews/v049-mutacao-no-ci.md`, intervalo 27c9c9ef..a8be3edf, no domínio: `.github/workflows/ci.yml`, `bin/forge-check`, `tests/mutantes/v046-ci-lote-e1.json`, `tests/test_forge_pronto.py`, `tests/test_selo_e_entrega.py`, `tests/test_suite_partes.py`

## O que a volta fechou
- A1 da rodada anterior (perna da matriz): `JOBS_DO_AGREGADOR` exige `CI/mutação (specs do diff) (*)`, e `checks_ruins` (bin/forge-check:1811-1812) casa a família pelo nome-base seguido de ` (`; toda perna precisa estar em pass, e nenhuma perna dá ausente. O par literal sem `(*)` segue por igualdade, sem afrouxar os demais.
- Fake alinhado ao GitHub (checklist 12): `perna()` em tests/test_forge_pronto.py dá aos agregados o nome com o sufixo da spec, o mesmo que o CI vivo mostra (`mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)`); o teste novo prova família em pass, uma perna em fail ou skipping, sem perna e o vizinho sem parêntese.
- A paridade `JOBS_DO_AGREGADOR` × ci.yml marca `(*)` só no job com `matrix:` e sem expressão de matriz no `name`; o job das partes segue pela expansão de `matrix.parte`.
- F6: `partir_o_ci` lê o topo e ids com dígito; as sondas S2 e S3 da segurança viraram teste de comportamento sobre o ci.yml real alterado, com `assertNotEqual` provando que a troca aconteceu.
- Guardas do diff: as duas linhas de bin/forge-check:1811-1812 têm quatro mutantes novos em `tests/mutantes/v046-ci-lote-e1.json` (o sufixo `(*)` ignorado, o corte do sufixo errado, a condição trocada e o parêntese da perna removido), com ids sem colisão com outras specs do pedido; o job `mutacao` rodou essa spec no head e passou (perna em pass, 34 s).
- Testes afetados, rodados aqui: `ProvaDoCi`, `FiacaoDoCI` e `Entrega`, 47 testes, OK.

## Achados
- A1 (recomendado) bin/forge-check:1812 · Sem spec no diff a matriz é `{"spec":[""]}`; nenhum run mostrou o nome dessa perna. Se o GitHub a nomear sem sufixo, o par `(*)` dá ausente em todo PR sem spec. Conferir no 1.º PR sem spec e, se preciso, aceitar o nome-base exato.

## Parecer
Aprovado. O A1 bloqueante da rodada anterior foi corrigido na fonte e no fake, com teste dos ramos de falha e mutantes declarados por guarda; a F6 ficou mais forte. O recomendado A1 desta rodada é risco não provado (o teste da linha tests/test_forge_pronto.py:471 trata o nome sem parêntese como ausente, o que é certo para o vizinho, mas a perna vazia pode ter esse nome): vira cartão depois do merge.
