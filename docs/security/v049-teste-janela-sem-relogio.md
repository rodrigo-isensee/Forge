---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-janela-sem-relogio
commit: 75fb74d002d5e5657fc04b418cdb14557ea80131
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (PR 1552, teste da janela sem relógio, E1.2464)

Escopo: a queda das 2 asserções de relógio (`assertLess(time.monotonic() - inicio, 20)`) em `tests/test_cobertura_por_operando.py`, `CustoECache` (S-A3b e S-A3d), e o fragmento `changelog.d/v049-teste-janela-sem-relogio.md`. Diff lido contra a base `dac4e3ba`.

Veredito: a queda não tira guarda de controle.
- S-A3b (`tests/test_cobertura_por_operando.py:363-367`): seguem a contagem de `ast.parse` do texto mutado (no máximo uma por troca) e a unicidade, que provam o custo e o cache. O relógio só repetia isso, sem ser determinístico.
- S-A3d (`tests/test_cobertura_por_operando.py:389-391`): o teto `4 * (total + folhas)` de `ast.dump` segue provando a janela sobre 4998 folhas.
- Sem fuga por lentidão: na análise da cobertura, `bin/forge-mutante` não tem prazo que aprove sozinho. O único prazo dele (`bin/forge-mutante:335-343`) é o da execução dos testes de mutante, e o estouro sai como `estouro`, sem aprovar. Se uma regressão superlinear entrar fora de `parse` e `dump`, ela deixa o job do CI lento e ele termina vermelho, ou seja, o portão falha fechado. Quem pode causar isso é o autor do próprio PR, e ele não ganha nada. Pela proporcionalidade, isso não é vulnerabilidade.
- A catraca (`R-CONFORMIDADE`) acusa a asserção perdida. O rótulo é do dono e ninguém contorna esse controle.

Gatilhos: controle do Forge (teste de guarda do analisador de cobertura)

## Achados

## Sondas

## Detalhe dos achados
Sem achados. Rodei `python3 -m unittest tests.test_cobertura_por_operando.CustoECache` no head: 4 testes OK em 8,5 s. CI do head `75fb74d0` (rodada 49710389928): suíte 1-10/10, instalação, mutação e verificações longas verdes. Os vermelhos `catraca` e `catraca (conferência)` são as 2 asserções perdidas e esperam o rótulo, como o brief prevê.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fiz só leitura estática e rodei o teste local. Este diff de teste não pediu varredura de segredos nem de dependências.
