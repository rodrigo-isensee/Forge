---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-conflito
commit: 099c856076ec571eaf6a6e87f4ee52a6895e1184
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.868), PR 1301, forge-abrir-pr recusa a branch em conflito com a base

## Rodada 1 (E1.868, head 099c8560)
Escopo: diff `399f3d81..099c8560` (o Base-sha é a merge-base com a develop), 1 commit (`099c8560`), 4 arquivos: `bin/forge-abrir-pr` (+22/-1), `tests/test_forge_abrir_pr.py` (+83, classe `ConflitoComABase`, 6 testes), a spec `tests/mutantes/v049-abrir-pr-conflito.json` (8 mutantes) e o fragmento `changelog.d/v049-abrir-pr-conflito.md`. Tamanho dentro do teto (H1).

- ci: 099c856076ec571eaf6a6e87f4ee52a6895e1184 verde
  - Run 47891864061 (headSha 099c8560): suíte 1 a 10, verificações longas, passos, instalação, teto de pulados e árvore provada, todos `pass`; catraca (conferência) `pass`. Pendente só `bateria (espera parecer)`.
- Testes afetados, um por vez: `python3 -m unittest tests.test_forge_abrir_pr.ConflitoComABase` dá `Ran 6 tests`, `OK`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-abrir-pr-conflito.json` no head, os 8 morreram (guardas em `bin/forge-abrir-pr:107` a `:113` e a chamada em `:244`). Cada linha de guarda do diff (`cod == 0`, `cod != 1 or not OID`, o retorno da falha, o filtro do campo vazio, o corte em 5 e o `e mais N`, o saneamento de controle) tem um mutante e um teste do ramo de falha.
- Leitura:
  - `conferir_conflito` usa o `fc.git` único (ambiente neutro, `bruto=True`), com `--end-of-options` antes da base e do HEAD; a base é a mesma que o `base_da_entrega` escolheu (a remota na frente), então o conflito é medido contra o que o GitHub vai mesclar.
  - Falha fechada: rc fora de 0/1, ou rc 1 sem OID no 1.º campo, vira falta que não afirma conflito; nada cria o PR. Com `--name-only`, o git lista cada arquivo uma vez, e o corte em 5 com `(e mais N)` é o pedido.
  - A ordem no `main` mantém mutante, catraca e remoto na frente (teste `test_mutante_e_catraca_seguem_na_frente_do_conflito`).
  - Testes de comportamento com repositório real e `git` falso que repassa ao git de verdade; nenhum lê o texto da fonte.
- Item do Entregar (E1.868, metade do E1.846 que o commit cita) bate com o commit.
- Integração: pelo brief, o PR só entra na develop depois da promoção da 0.49.2.

## Achados
- A1 (recomendado) tests/test_forge_abrir_pr.py:652 · o teste da base com traço sai com rc 2 no `base_da_entrega` (o rev-parse de `-x` falha antes), então nunca chega ao merge-tree: o `--end-of-options` fica sem teste que o exerça; renomeie o teste ou prove a defesa com um git falso.

## Parecer
Aprovado no head 099c8560: a recusa faz o que o E1.846 pede, falha fechada no erro do git, saída sem caractere de controle, guardas todas com mutante morto e CI do head verde. O A1 é cosmético na cobertura (a defesa existe e outro portão a barra antes) e vira cartão depois do merge.
