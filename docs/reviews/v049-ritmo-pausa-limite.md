---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-pausa-limite
commit: e2c127271745d6705e593d2f698ccb3f8f7010c4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1490, SUG-AVISO-LIMITE-DA-CONTA 2.ª parte, autor E1.2183, review E1.2188)

Diff `47d59984..e2c12727`, 2 commits (`feat(ritmo)` e `test(ritmo)`), 5 arquivos: `bin/forge-ritmo` (+65 -2, 59 linhas de código,
dentro do teto H1), `tests/test_ritmo.py` (classe `PausaPorLimite`, 5 testes), as duas specs de mutante e o fragmento
`changelog.d/v049-ritmo-pausa-limite.md`. Um comportamento só; `bin/forge-check` e `.github` intocados, como a E1.2183 pede.

- ci: e2c127271745d6705e593d2f698ccb3f8f7010c4 verde

`gh pr checks 1490` no head: suíte 10/10, instalação, verificações longas, python 3.14, passos e as duas `mutação (specs do diff)`
verdes; pendente só `bateria (espera parecer)`. Rodei à mão só os testes do diff: `python3 -m unittest tests.test_ritmo.PausaPorLimite`,
5 testes OK. Mutação citada do CI, sem refazer.

## Parecer
Aprovado.

1. Escopo: faz o que a E1.2183 pede, nem mais. O registro só acontece no modo de leitura e só com `não medido`
   (`bin/forge-ritmo:269`); com uso medido nada muda, e há teste para isso (`test_uso_medido_nao_registra`).
2. Arquitetura e regras: grava pelo `forge-check movimento` em subprocesso (`-I`, lista de argumentos, sem shell), herdando a trava do
   quadro, a recusa de link e o histórico só acrescentado; não duplica mecanismo. Só disco local, sem rede (`R-CUSTO`). Nada da
   transcrição vai ao quadro: o cartão e o motivo levam só a hora formatada; a saída de erro do movimento é limpa de caractere de
   controle e cortada em 200.
3. Legibilidade: `pasta_das_sessoes` tirou a duplicação com `uso_da_janela`; funções curtas, nomes claros, comentários de contrato.
4. Entradas: a leitura da recusa cobre lista, texto, booleano, zero, `NaN`/infinito e número enorme (ValueError, TypeError,
   OverflowError, OSError); retomada passada ou além de 7 dias descartada; arquivo velho e link (arquivo e pasta) não lidos.
5. Segurança: sem injeção (argumentos em lista), sem seguir link; o parecer da segurança (E1.2190) é dela, em paralelo.
7. Testes: 2 vermelhos na base e 3 de regressão dos ramos que não registram; o "uma vez por retomada" é provado rodando duas vezes.
   Guardas do diff com mutante um por operando nas duas specs (14), mortos no CI.
9. Commits limpos, Conventional Commits em português, fragmento de changelog presente; critério de reversão no PR.

Observado sem virar achado: o ID do cartão usa o fuso local (o mesmo do `movimento`) e a checagem "já no quadro" fica fora da trava,
então duas execuções simultâneas poderiam gravar duas linhas de histórico; o `movimento` não duplica a linha do KANBAN.md
(ele tira a anterior), então o efeito é só uma linha a mais no histórico, sem defeito para o quadro.
