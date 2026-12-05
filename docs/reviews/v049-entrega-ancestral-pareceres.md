---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-ancestral-pareceres
commit: f32fa400dc837d0f48d8f55cd547c042a9aa0bc7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.593, PR 1262, cartão ENTREGA-REVALIDACAO-HEAD-DE-PARECER), volta 1

- ci: f32fa400dc837d0f48d8f55cd547c042a9aa0bc7 verde

## Achados
- A1 (recomendado) bin/forge-check:3943 · as cláusulas `len(pais) != 1` (merge depois de X) e `not nomes` (commit vazio) não têm teste de comportamento; M3 só muta o `all(...)`. Um caso com merge de parecer depois de X fecharia a lacuna (cartão nas ideias; da 1.ª rodada, sem mudança).

## Parecer
Aprovado no head f32fa400 (volta 1, corrige o A1 da segurança).

- Delta lido (`forge-check parecer delta docs/reviews/v049-entrega-ancestral-pareceres.md`, intervalo 87409a67..f32fa400): no domínio só `bin/forge-check` (a linha do `isento` em `linhas_de_entrega` e o `autores` em cache), `tests/test_entrega_ancestral_pareceres.py` (1 caso novo) e as specs `tests/mutantes/v049-entrega-ancestral-pareceres.json` (M6 reancorado) e `-2.json` (M1, M2 novos). Os commits de parecer do intervalo ficam fora do domínio.
- O conserto é a condição do E50.6 (A4) de `parecer_mesclado_na_volta` (`bin/forge-check:3976`), a mesma que a segurança pediu: com `autores_da_volta` vazio (falha fechada) ou com o papel do portão nele, o parecer sobre o código só sai do M2 se for o trazido. Fica dentro da exceção do dono (só a função da entrega e os testes dela); o código do item soma cerca de 40 linhas, um comportamento, dentro do teto H1.
- Falha antes, passa depois: `test_parecer_do_papel_autor_da_volta_segue_fora` (a S1 da segurança) com o `bin/forge-check` de 87409a67 cai (`AssertionError: 0 != 1`); no head, `tests.test_entrega_ancestral_pareceres` dá 15 OK.
- Guardas: 3 linhas de guarda mudadas no delta, um mutante por linha: M1 (`-2.json`, tira a guarda nova, morto pelo teste novo), M2 (`-2.json`, tira o `or sobre_o_codigo`, morto por `test_so_pareceres_depois_de_x_grava_a_conferida`) e M6 (reancorado no `sobre_o_codigo = ancorado and ...`). Os três `de` são únicos no arquivo. A mutação é do CI.
- CI do f32fa400 verde em `gh pr checks 1262` (run 47556948033, suíte 1-10, bateria, instalação, catraca da conferência), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho.
