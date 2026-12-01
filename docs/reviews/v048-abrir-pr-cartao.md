---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-cartao
commit: ff74d1fef6422956600b55313370a661178c7165
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.882, PR 1079, 1ª rodada no head ff74d1fe)

Escopo: só o diff contra a develop (Base-sha e83f6403), um commit (ff74d1fe, E14.830, QUADRO-ATUALIZADO-PELO-MERGE (b)): `bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, `tests/mutantes/v048-abrir-pr-cartao.json`, `changelog.d/v048-abrir-pr-cartao.md`.

- ci: ff74d1fef6422956600b55313370a661178c7165 verde

## Ferramentas (citadas, sem refazer)
- `gh pr checks 1079` no head ff74d1fe: suíte 1/5 a 5/5, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada e catraca (conferência) em `pass`; só `bateria (espera parecer)` pendente, à espera dos pareceres.
- Mutantes declarados (`bin/forge-mutante --processos 1 --base e83f6403 tests/mutantes/v048-abrir-pr-cartao.json`): M1 a M6 morreram (linhas 106, 106, 111, 146, 147, 192). `--cobertura --base e83f6403`: as guardas 106, 111, 146 e 147 cobertas pela spec.
- Testes afetados (`python3 -m unittest tests.test_forge_abrir_pr`, ambiente limpo com TMPDIR): 29 OK.

## Leitura
1. Faz o que a etapa pede: cada `--cartao` vira `Cartão: <ID>`; pelo modelo em `O que muda`, depois do pedido; com `--corpo`, no fim e só se faltar. Sem cartão, o corpo dado segue byte a byte igual (teste).
2. Contrato com o leitor: a linha gerada casa o `cartoes_do_corpo` do `bin/forge-fechar` (linha inteira `Cartão: <ID>`, fora do título) e a forma do ID é a mesma (`[A-Za-z0-9][A-Za-z0-9._-]{0,79}`); ID fora dela é erro de uso (2) antes do `gh`, com teste dos cinco ramos ruins e do limite de 80.
3. A linha entra antes da catraca `pr-texto`, então o corpo conferido é o enviado.
4. Tamanho: cerca de 25 linhas de código, um comportamento (H1). Docstring atualizada com a opção e a reversão; fragmento de changelog presente.

## Achados
- A1 (recomendado) tests/test_forge_abrir_pr.py:255 · três linhas em branco antes de `class CartaoNoCorpo` (PEP 8 pede duas); ajuste de formato no próximo toque do arquivo.
- A2 (recomendado) docs/fechamento-integrador.md:30 · o guia descreve a linha `Cartão: <ID>` que o forge-fechar lê, mas não cita que o `forge-abrir-pr --cartao` a escreve; uma frase fecharia o caminho para quem lê só o guia.

## Parecer
Aprovado. O comportamento novo está coberto por teste de cada ramo e por mutante que morre em cada guarda; o formato gerado é o que o `forge-fechar` lê. Os dois achados são recomendados e viram cartão depois do merge, sem devolver a entrega.
