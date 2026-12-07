---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-erros-linha-narrativa
commit: 37d172be9408aa3e97feb153cafa24073a90b96e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049-erros-linha-narrativa (E1.871, PR 1300, volta 1)

- ci: 37d172be9408aa3e97feb153cafa24073a90b96e verde

`gh pr checks 1300` (rc 0): run 47899466307 no headSha 37d172be, conclusão success; suíte 1/10 a 10/10, instalação, verificações longas, passos, catraca, catraca (conferência), teto de pulados e bateria (pareceres) pass.

## Delta lido
`forge-check parecer delta docs/reviews/v049-erros-linha-narrativa.md`, intervalo d986de19..37d172be, domínio código e testes: `bin/forge_erros.py`, `changelog.d/v049-erros-linha-narrativa.md`, `tests/mutantes/v048-forge-erros.json`, `tests/mutantes/v049-erros-linha-narrativa.json`, `tests/test_forge_erros.py`. Só isso foi relido.

## O que li
- `bin/forge_erros.py:25-26,71`: a marca conta quando abre o texto depois da hora ou abre uma frase (`. `, `; `, `(`, outra `hh:mm: `), sem `-` nem letra colada (`(?![-\w])`, que também barra o recuo do `[A-Z]+`), e a busca corre no texto depois da hora com os trechos entre crases trocados por uma crase só. 5 linhas a mais, 2 a menos; um comportamento (H1 dentro do teto).
- `tests/test_forge_erros.py`: 3 testes de comportamento (frase depois da narração conta; hora repetida conta; crase, `ERRO-JARVIS-3` e `ESCAPES` não contam). O A1 da 1.ª rodada (hora repetida) está resolvido pelo `test_hora_repetida_antes_da_marca_conta` e pelo mutante que tira a alternativa da hora repetida em `bin/forge_erros.py:25`.
- Mutantes: 7 em `tests/mutantes/v049-erros-linha-narrativa.json`, um por ramo da guarda (crase, `-`/letra colada, hora repetida, abertura do texto, `; `, `(`, alternativa vazia); o da guarda da marca em `tests/mutantes/v048-forge-erros.json` realinhado à linha nova (AR-12).
- `changelog.d/v049-erros-linha-narrativa.md` descreve o comportamento novo.

## Verificação
- `python3 -m unittest tests.test_forge_erros`: 54 testes, OK.
- `bin/forge-mutante` recusou pela trava de carga (load1/nproc 1.00, teto 0.75); apliquei à mão numa cópia (`git archive` do head): os 7 da spec v049-erros-linha-narrativa e o da guarda da marca da spec v048-forge-erros, com o `de` presente uma vez cada, morrem todos nos testes declarados.
- Medida na pasta de controle (`erros_dos_pedidos` de cada revisão): base 399f3d81 388 chaves, d986de19 147, head 335; nenhuma do d986de19 sai, nenhuma fora da base entra, 53 da base saem. v049 no head: 8 chaves, com a das 19:50 de 05/12 (`v049@2026-12-05 19:50#0970d823`).
- Das 53 que saem, 4 estão nas retros (`v049@2026-12-04 23:38#0a7d37b4`, `10:57#f247bb32` e `11:26#072e996d` em erros-0.49.0.md; `14:00#3e3d833c` em erros-0.49.1.md), todas anotadas lá como "menção, não erro"; nenhuma é erro classificado. Chave a mais na retro não pesa: `falta_na_retro` só confere as chaves que a ferramenta conta; no head, `falta_na_retro('0.49.1')` vazia.

## Parecer
Aprovado no 37d172be. A volta faz o que a E1.845 pede: a narração que cita a marca deixa de contar e o erro anotado depois da narração ou de outra hora volta a contar. O merge espera a promoção da 0.49.2 (brief E1.845).
