---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-erros-linha-narrativa
commit: d986de19e97ac5307692d98aaffc878c98556d48
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049-erros-linha-narrativa (E1.859, PR 1300)

- ci: d986de19e97ac5307692d98aaffc878c98556d48 verde

`gh pr checks 1300` no head: suíte 1/10 a 10/10, instalação, verificações longas, passos, catraca (conferência) e teto de pulados pass; só `bateria (espera parecer)` pendente, que espera este parecer.

## O que li
- `bin/forge_erros.py:68`: a guarda passa de `MARCA_DE_ERRO.search(linha)` a `MARCA_DE_ERRO.match(linha, d.end())`; o padrão da marca não muda. 2 linhas de código, um comportamento (H1 dentro do teto).
- `tests/test_forge_erros.py`: 2 testes de comportamento (marca no meio da frase não conta; `ERRO-JARVIS:` livre conta com classe None e a forma completa mantém a classe).
- `tests/mutantes/v049-erros-linha-narrativa.json` (mutante novo da guarda) e o `de` da guarda da marca em `tests/mutantes/v048-forge-erros.json` realinhado à linha nova (AR-12).
- `changelog.d/v049-erros-linha-narrativa.md`.

## Verificação
- `python3 -m unittest tests.test_forge_erros`: 51 testes, OK.
- Mutantes: o `bin/forge-mutante` recusou pela trava de carga (load1/nproc 1.00, teto 0.75); apliquei à mão numa cópia: em `bin/forge_erros.py:68`, `match(linha, d.end())` trocado por `search(linha)` (spec v049-erros-linha-narrativa) e a guarda da marca removida (spec v048-forge-erros) morrem nos testes declarados (FAILED nos dois).
- Medida do PR conferida na pasta de controle: `erros_dos_pedidos` no v049 dá 12 chaves na base 399f3d81 e 7 no head, todas com classe None.

## Achados
- A1 (recomendado) bin/forge_erros.py:68 · Linha de erro real com hora repetida antes da marca (`- 2026-11-17 10:57: 11:0x: ERRO-JARVIS: ...`, 24 linhas em v047, v0474, v0456, v0457, versao-035/037/038/041) deixa de contar; janelas já fechadas, mas o formato pode voltar. Sugestão: avisar na anotação.

## Parecer
Aprovado no d986de19. Faz o que a E1.845 pede, nem mais nem menos: só a marca que abre o texto depois da hora vira erro, e a narração deixa de parar o fechamento. A1 é recomendado: nenhuma linha das janelas abertas (v048, v049) cai; vira cartão depois do merge. O merge espera a promoção da 0.49.2 (brief E1.845).
