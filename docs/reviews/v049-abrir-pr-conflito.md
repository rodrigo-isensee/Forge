---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-conflito
commit: 0d41da0ac3fc97781f9149b4307f94e2f866898e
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

Achado da rodada 1: A1 (recomendado) em tests/test_forge_abrir_pr.py:652, o `--end-of-options` sem teste que o exercesse.

Parecer da rodada 1: aprovado no head 099c8560.

## Rodada 2 (E1.898, head 0d41da0a, revalidação)
Delta lido: `forge-check parecer delta docs/reviews/v049-abrir-pr-conflito.md`, intervalo `099c8560..0d41da0a`, no domínio `bin/forge-abrir-pr`, `changelog.d/v049-abrir-pr-conflito.md`, `tests/mutantes/v049-abrir-pr-conflito.json`, `tests/mutantes/v049-abrir-pr-conflito-2.json` e `tests/test_forge_abrir_pr.py`; o resto do delta são pareceres.

- ci: 0d41da0ac3fc97781f9149b4307f94e2f866898e verde
  - Run 47921303727 (headSha 0d41da0a): suíte 1 a 10, verificações longas, passos, instalação, teto de pulados, python 3.14 e `bateria (suíte verde, falta parecer)` todos `success`. O head atual 73a76047 só soma o parecer da segurança em docs/security/.
- Testes afetados, um por vez: `python3 -m unittest tests.test_forge_abrir_pr.ConflitoComABase` dá `Ran 8 tests`, `OK`.
- Mutantes no head 0d41da0a: as duas specs (`tests/mutantes/v049-abrir-pr-conflito.json` e `-2.json`) com todos mortos. As guardas novas têm mutante: a faixa C1 do `CONTROLE` (`bin/forge-abrir-pr:53`), o ramo Cf do `sem_controle` (`:103`) e o `--end-of-options` do merge-tree (`:110`); a guarda de saneamento antiga foi reapontada para a chamada do `sem_controle` (`:117`).
- Leitura:
  - `sem_controle` troca C0, DEL, C1 e categoria Cf por `?`, caractere a caractere; o `CONTROLE` só é usado ali, então ampliar a faixa não muda outro caminho. O decode com `replace` gera U+FFFD, que não é controle e passa.
  - O teste do C1 e do Cf usa nome real em conflito (U+009B e U+202E) e confere a saída `a?31mB?C` e a ausência dos dois caracteres; o do `--end-of-options` grava os argumentos do merge-tree num `git` falso da pasta temporária do teste e repassa ao git de verdade. Nenhum lê a fonte.
  - O A1 da rodada 1 fechou: a defesa agora tem teste que a exerce e mutante que morre.
  - O fragmento do changelog descreve o saneamento novo; o teto H1 segue folgado (+10/-2 no código).
- Nenhum furo novo no delta.

## Parecer
Aprovado no head 0d41da0a: a volta 1 do E1.846 fecha a sonda da segurança (C1 e Cf viram `?`) e o A1 do review, com teste de comportamento e mutante morto para cada guarda nova, e CI do head verde.
