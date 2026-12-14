---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-quedas-aceitas
commit: a86e4e2532583df627b941ca3a2d207b9dbbc8c5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2089), PR 1473, aviso do rascunho lista as quedas de contagem aceitas

## Rodada 1 (E1.2089, head a86e4e25)
Escopo: diff `ae04ec12..a86e4e25`, 1 commit (`a86e4e25`, item E1.2083), 4 arquivos: `bin/forge-abrir-pr` (+11/-2), `tests/test_forge_abrir_pr.py` (+2), a spec `tests/mutantes/v049-abrir-pr-quedas-aceitas.json` (Q1, Q2) e o fragmento `changelog.d/v049-abrir-pr-quedas-aceitas.md`. Tamanho dentro do teto (H1): 11 linhas de código, 1 comportamento.

- ci: a86e4e2532583df627b941ca3a2d207b9dbbc8c5 verde
  - Run 49240762149 (headSha a86e4e25, completed success): suíte 1 a 10, verificações longas, passos, pareceres, instalação, python 3.14, teto de pulados, árvore provada e `bateria (suíte verde, falta parecer)` `pass`; catraca e catraca (conferência) `pass`. Pendente só `bateria (espera parecer)`.
- Contagem por severidade: 0 bloqueante, 1 recomendado.
- Leitura:
  - Faz o que o E1.2083 pede: `quedas_aceitas` lê só as linhas que o `QUEDA` casa inteiras, e o aviso só a consulta depois que `so_falta_o_rotulo` devolveu motivos; como uma queda não aceita deixa um motivo vazio e zera o retorno, toda queda listada é uma queda que o rótulo cobre. Sem queda, o texto do aviso fica igual ao da base.
  - `so_falta_o_rotulo` mantém a assinatura e o retorno (o test_a5 a chama direto); a ordem das quedas segue a saída da catraca.
  - Testes do comportamento pelo binário real (`TesteApagadoDepoisDoPr`, 7 testes, OK no head): o test_a2 cobre o lado com queda, o test_a1 o lado sem queda.
  - Mutantes rodados à mão (o `bin/forge-mutante` recusou pela carga: `load1/nproc 1.00 no teto 0.75`), texto restaurado de cópia, com `PYTHONDONTWRITEBYTECODE=1`: Q1 morto pelo test_a2 (`'caíram de' not found`), Q2 morto pelo test_a1 (`'caíram de' unexpectedly found`). Mutante extra Q3, que troca N e M no f-string de `quedas_aceitas` (bin/forge-abrir-pr:99), ficou vivo nos 7 testes da classe: ver A1.
  - Item do Entregar (E1.2083) bate com o commit; sem `sem teste:` pendente. Regras citadas pelo ID: R-REVIEW, R-FLUXO, R-CONFORMIDADE.

## Achados
- A1 (recomendado) tests/test_forge_abrir_pr.py:773 · o test_a2 afirma só o trecho fixo "caíram de"; o mutante que troca N e M (ou tira a contagem) em bin/forge-abrir-pr:99 sobrevive. Afirmar a queda exata do caso (nome da contagem e os dois números) fecha o vão.

## Sondas

## Parecer
Aprovado no head a86e4e25: 0 bloqueante, 1 recomendado (A1, vira cartão depois do merge, R-REVIEW). Código correto e pequeno, guardas com mutante declarado e morto; CI do head verde fora `bateria (espera parecer)`.
