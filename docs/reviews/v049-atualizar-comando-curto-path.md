---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-comando-curto-path
commit: d20c1f83eb170b9bfd9198102608cada592426c8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.862), PR 1299, comando curto só com o atalho no PATH

## Rodada 1 (E1.862, head d20c1f83)
Escopo: diff `399f3d81..d20c1f83` (Base-sha do brief, que é a merge-base). São 2 commits, `9fb60e6d` (fix) e `d20c1f83` (realinhamento do mutante do v048 na guarda nova), em 5 arquivos: `bin/forge-atualizar` (+12/-3 de código, dentro do teto H1), `tests/test_atualizar_tropecos.py`, as specs `v049-atualizar-comando-curto-path.json` (nova) e `v048-atualizar-tropecos.json` (um mutante realinhado), e o fragmento do changelog.

- ci: d20c1f83eb170b9bfd9198102608cada592426c8 verde
  - Run 47886210859 (CI, headSha d20c1f83, `completed success`: suíte 1 a 10/10, passos, verificações longas, instalação, teto de pulados) e run 47889070189 (catraca e catraca (conferência), `pass`). Pendente só `bateria (espera parecer)`, que espera os pareceres.
- Testes afetados no head: `python3 -m unittest tests.test_atualizar_tropecos` dá `Ran 17 tests`, `OK`.
- Mutantes (`bin/forge-mutante`, 1 processo, no head): os 4 de `tests/mutantes/v049-atualizar-comando-curto-path.json` morreram, 2 em `bin/forge-atualizar:52` (tirar o atalho executável ou o PATH da condição) e 2 em `:44` (aceitar entrada relativa e comparar sem `realpath`); o realinhado de `tests/mutantes/v048-atualizar-tropecos.json` (`if False:` na linha 52) morreu. `--cobertura --base 399f3d81`: as linhas 44 e 52 cobertas; a spec v048 mudou só no `de`, com a mesma troca e o mesmo teste.
- Leitura:
  - `comando_forge` exige o atalho executável (`os.access` com `X_OK`, que recusa alvo inexistente e modo 0644) e `pasta_no_path`; `pasta_no_path` compara por `realpath` e descarta a entrada não absoluta antes (vazia, `.` e relativa resolveriam para a pasta atual). Faz o que o cartão pede, sem mais.
  - Os 6 testes de `ComandoCurto` verificam comportamento pela função carregada do script, sem ler texto da fonte; `HOME` e `PATH` vão por `mock.patch.dict`, e o `chdir` volta por `addCleanup`. O teste antigo de `ForaDoPath` passou a pôr a pasta no PATH, coerente com a regra nova.
  - Os itens do Entregar batem com os commits (E1.847 nos dois). O fragmento em `changelog.d/` descreve o comportamento.
- Integração: o brief condiciona a entrada na develop à promoção da 0.49.2; não é critério deste parecer, fica para o fechamento.
- Veredito: aprovado, com o A1 (recomendado).

## Achados
- A1 (recomendado) bin/forge-atualizar:44 · PATH com `~/.local/bin` literal (o bash expande o til na busca) não é absoluto e cai no caminho completo; só sugere a mais, o comando dado funciona. Cartão: tratar `~` no início da entrada com `os.path.expanduser`, com teste.

## Parecer
Aprovado no head d20c1f83: correção pequena, guardas com mutante morto e teste de comportamento, CI do head verde. O A1 vira cartão depois do merge.
