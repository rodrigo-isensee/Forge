---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pr-slug-mensagem
commit: b34935bec429e62c1891909f73faad3635f6c47a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2365, PR 1532, E1.2362 FORGE-CHECK-PR-SLUG-SEM-PARECER)

Escopo: diff `4f67ac18..b34935be` (5 arquivos; código: `bin/forge-check` +7/-2 e `bin/forge-testes` +1/-1, 9 linhas, dentro do H1).

## Parecer
Aprovado. O item faz o que a E1.2362 pede e só isso: a ajuda de `forge-check pr` diz que o argumento é o id do pedido, o `pedido:` do frontmatter (`bin/forge-check:13376`), e, quando o argumento é o nome de um arquivo de parecer daquela pasta, a linha "sem parecer" ganha a dica com o `pedido:` certo, passado por `nome_seguro` (`bin/forge-check:2379` e `2383`). Rc e conferência não mudam: a dica só se soma ao `motivo` de um `ausente` que já saía, e `dica` volta a vazia em cada tipo do laço, então não vaza de reviews para QA ou segurança.

- Testes: `tests/test_forge_check_pr_slug.py` cobre a ajuda, o caso positivo, o id certo sem dica, nome sem arquivo com a mensagem de hoje e arquivo sem `pedido:` ou sem frontmatter (sem Traceback). Subprocesso com `-I` e ambiente da base `Repositorio`. Rodei o módulo nesta cópia: 5 testes, OK.
- Guardas: a linha 2379 tem um mutante por conjunção (o `campos is not None`, o `campos.get("pedido")` e o `==`) e a linha 2383 tem o mutante da remoção, todos com teste de comportamento do ramo; o CI `mutação (specs do diff)` passou no head (cito, sem refazer). Nenhuma spec antiga de `tests/mutantes/` cita as linhas mudadas (grep pelo texto antigo, sem resultado), então não havia o que realinhar.
- Fora da lista do brief, `bin/forge-testes`: a mudança é só incluir `test_forge_check_pr_slug` na tupla `FORGE_CHECK` do mapa. É necessária: com o `bin/forge-testes` da base e o teste novo, `tests.test_testes_tocados.MapaDoForgeCheck` falha (`Lists differ: ['test_forge_check_pr_slug'] != []`); com a mudança, passa. É a consequência mecânica do teste pedido, não um comportamento novo, e o autor a registrou no histórico. Aceito, sem achado.
- Fragmento `changelog.d/v049-pr-slug-mensagem.md` em `### Corrigido`, coerente com o tipo `fix`. Commits em Conventional Commits, um por mudança coerente (código, teste do ramo, mapa).

- ci: b34935bec429e62c1891909f73faad3635f6c47a verde
`gh pr checks 1532` no head: suíte 1/10 a 10/10, instalação, mutação (lista e specs do diff), verificações longas, passos e teto de pulados verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
