---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-attr-source
commit: b49ac1fdab7e28c099b7a2a65d5ca9719d2b8929
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1387, PR 1386, conferir_conflito com --attr-source da árvore vazia)

- ci: b49ac1fdab7e28c099b7a2a65d5ca9719d2b8929 verde

## Escopo lido
Diff `261ce0da..b49ac1fd`, um commit: `bin/forge-abrir-pr` (+5 −2, `conferir_conflito`), `tests/test_forge_abrir_pr.py` (dois testes em `ConflitoComABase`), `tests/mutantes/v049-abrir-pr-attr-source.json` (AS1) e o fragmento `changelog.d/v049-abrir-pr-attr-source.md`.

## Checklist
1. Faz o que o item pede (A1 e S7 dos ataques 295): o `merge-tree` do `conferir_conflito` lê os atributos da árvore vazia, e o `merge=union` do `.gitattributes` da branch não torna limpo o conflito com a base. Nada além disso.
2. Arquitetura e regras: mesma receita do `juncao_limpa` do `bin/forge-check` (`hash-object -t tree /dev/null` e `--attr-source=<vazia>`), sem mecanismo novo; sem custo (`R-CUSTO`), neutro (`R-NEUTRO`); fragmento do changelog no lugar certo.
3. Legível: a docstring diz a regra e o modo de falha.
4. Erros: falha fechada. Se o `hash-object` falhar, o `--attr-source=` vazio faz o git sair com erro, que cai no ramo existente `conflito: não consegui provar` (falta, sem afirmar conflito). O `hash-object` sem `-w` não grava objeto; a árvore vazia é conhecida do git.
7. Testes: o caso do defeito (branch com `merge=union` e conflito real: `rc=1`, falta `conflito com develop: c.txt`, nenhuma chamada ao `gh`) e o controle (mesma branch sem conflito abre o rascunho, uma chamada ao `gh`). Rodei os dois: `Ran 2 tests ... OK`.
   Guardas do diff: a linha mudada tem o mutante AS1; mutação oficial (`/root/.forge-contrib/mutante-1386.log`, rc=0): `AS1 · morreu · bin/forge-abrir-pr:113`.
9. Commit: Conventional Commits em português, mensagem com o motivo.
11. Sem teste de ausência novo cujo alvo mudou.
12. Os testes usam o `git` real no repositório temporário; o `gh` é o falso já existente, só contado.
13. Sem flag.

Tamanho (H1): 7 linhas de código em `bin/forge-abrir-pr`, um comportamento só.

## Parecer
Aprovado. Correção pequena, igual à do `forge-check` já revisada, com teste do defeito, teste de controle e mutante morto no head. CI do head `b49ac1fd` verde em todos os checks concluídos; só `bateria (espera parecer)` aguarda os pareceres. Resíduo conhecido, igual ao do `juncao_limpa`: o `--attr-source` não cobre o `info/attributes` local, que só o próprio autor grava e que o GitHub não lê; não abre buraco no alcance deste item.
