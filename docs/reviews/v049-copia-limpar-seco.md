---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-seco
commit: 5e65c87f66245b100b31b08667699e8272d20727
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049, forge-copia limpar --seco (PR #1290, E1.775; review E1.789)

Li o diff `0577bd10..5e65c87f`, com 3 commits e 6 arquivos: `bin/forge-copia` (+43 −13), seis testes novos em `tests/test_forge_copia.py`, a spec nova `tests/mutantes/v049-copia-limpar-seco.json` (M1 a M4), o M11 de `v0479-limpeza-fim-item-2.json` e o M8 de `v049-copia-caminho-real.json` realinhados, e o fragmento em `changelog.d/`. A referência é a PR-2 do desenho `docs/arquitetura/limpeza-clones-velhos.md` (critérios A1 e A10).

- ci: 5e65c87f66245b100b31b08667699e8272d20727 verde

`gh pr checks 1290` no head `5e65c87f`: as 10 partes da suíte, `instalação (python 3.14)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (passos)`, `teto de pulados`, `catraca` e `catraca (conferência)` passaram. Só `bateria (espera parecer)` fica pendente, à espera deste parecer, e os jobs ignorados são os de push na develop.

## O que foi conferido
1. **Faz o que a PR-2 pede, nem mais nem menos.** A conferência saiu inteira para `avaliar()`, que devolve `(motivo, None)` ou `(None, cópia)`. `apagar()` ficou com a segunda leitura de `sujeira()` e a remoção, sem mudança. O `limpar` sem `--seco` mantém a mesma ordem de checagens, as mesmas mensagens e os mesmos códigos: cada `return recusa(x)` virou `return x, None`, e o `recusa` é chamado uma vez só, em `limpar()`. Com `--seco`, o fluxo para antes de `apagar()`: sai 0 com "sairia" ou 2 com o motivo do limpar. `--seco` fora do `limpar` é recusado.
2. **A1, nada apagado.** O teste compara um retrato da cópia e do `.git` da origem (inode, tamanho e mtime) antes e depois do `--seco`, nos dois casos: a cópia sai e a cópia fica. A worktree continua registrada. Cada tipo de trabalho (mudança, stash, commit fora da origem) leva a rc 2 com o motivo, e o PR aberto também.
3. **A10, nome hostil.** Na mensagem "sairia", a pasta e a branch saem com `repr`. O teste usa `$(touch ...)` e um caminho que começa com `-x` e confere que nenhum `pwned` foi criado. O argv continua em lista, sem shell. Na mensagem de quem fica, o repr não é aplicado (A1 abaixo).
4. **Guardas e mutantes.** As quatro guardas novas (`bin/forge-copia:408` `if motivo` em `limpar`, `:410` `if seco`, `:412` a escolha entre detach e branch, `:433` `--seco` fora do limpar) têm mutante em `tests/mutantes/v049-copia-limpar-seco.json`, cada um com teste de comportamento. As guardas cujo `return` mudou continuam cobertas: os mutantes de `:373` (`v049-copia-caminho-real.json`) e de `:380` (`v0479-limpeza-fim-item-2.json`) foram realinhados, e os de `if antes`/`if depois` em `v0479-limpeza-fim-item-4.json` ainda aplicam. Rodei `bin/forge-mutante` nas quatro specs: todos os mutantes morreram. `--cobertura --base 0577bd10` não mostra guarda descoberta.
5. **Suíte do item.** `python3 -m unittest tests.test_forge_copia.Limpar` rodou 47 testes, todos OK.
6. **Tamanho (H1).** O código tem cerca de 43 linhas adicionadas em `bin/forge-copia` (o desenho estimou ~80) e um só comportamento.
7. **Regras.** `R-CUSTO`: só git local. `R-NEUTRO`: nada de projeto. O fragmento de `changelog.d/` está presente e o `CHANGELOG.md` não foi tocado. Os commits seguem os Conventional Commits em português, e os itens do Entregar do autor (código, testes, spec e fragmento) estão nos 3 commits.

## Achados
- A1 (recomendado) bin/forge-copia:381 · A mensagem de quem fica ("o item de {branch} não acabou") mostra a branch crua, sem o repr que o A10 do desenho pede na tela; o --seco a herda do limpar. Vem de antes do diff e não é defeito de execução (argv em lista). Vira cartão: usar {branch!r}.
- A2 (recomendado) tests/test_forge_copia.py:858 · Nenhum teste de --seco cobre o clone em --detach do fechamento: o texto "em --detach (clone do fechamento) sairia" não é afirmado, e o mutante de :412 morre só pelo lado da branch. Vira cartão: um caso seco no clone destacado na base.

## Parecer
**Aprovado** no head `5e65c87f66245b100b31b08667699e8272d20727`. A separação entre `avaliar()` e `apagar()` é limpa e mantém o `limpar` igual ao de antes. O `--seco` faz a mesma conferência, não toca em nada (o retrato do disco prova) e diz o motivo. As guardas têm mutante que morre, e o CI do head está verde. A1 e A2 são recomendados, viram cartão depois do merge e não bloqueiam.
