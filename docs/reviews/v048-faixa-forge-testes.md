---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-forge-testes
commit: e75d6d3fc256f32fa53f9efd91af5c077b26f4d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, faixa bin/forge-testes (PR 1012, 2.ª rodada, E14.386)

Escopo: AFETADOS-LOCAIS (E14.341), volta 1 (E14.375). A 1.ª rodada (E14.368, no 7b2b563b) reprovou com A1 (CI vermelho em test_afetados_catraca_custo) e A2 (quem roda o módulo de teste pelo nome pontuado ficava fora do plano). Esta rodada lê só o delta.

Delta lido: `forge-check parecer delta docs/reviews/v048-faixa-forge-testes.md`, intervalo `7b2b563b..e75d6d3f`, commits 4d9f9527 e e75d6d3f. Arquivos: `bin/forge-testes` 436-445 (`citam_o_nome` e `cita_o_nome`, 9 linhas de código, abaixo do teto H1), `tests/test_afetados_catraca_custo.py`:121, `tests/test_forge_testes.py` 56-62, `tests/test_testes_tocados.py` 948-961 e M7 e M8 em `tests/mutantes/v048-faixa-forge-testes.json`. O resto da branch já foi lido no 7b2b563b.

## Achados
- A1 (recomendado) bin/forge-testes:445 · o regex lê comentário e docstring, e o ponto final de uma frase conta como nome pontuado: a docstring "do test_pesos_teto." (tests/test_hooks.py:750) põe o test_hooks (195 s) no plano do test_pesos_teto (0,2 s). Exigir `\.[A-Z]` depois do nome, como o teste da MapaCobre já faz, tira esse caso.

## Sondas
- S1 · planejar(["tests/test_fechar_pr_numero.py"]) no e75d6d3f · espera: test_fechar_tmp no plano · obtido: dirigido, 13 módulos, com test_fechar_tmp (A2 da 1.ª rodada resolvido)
- S2 · cita_o_nome de cada módulo de tests/ contra os textos dos outros, no e75d6d3f · espera: só dependência de verdade · obtido: 138 arestas, quase todas redundantes (varredura de tests/ ou import); com custo, só test_hooks no plano do test_pesos_teto (A1)

## Verificação
- ci: e75d6d3fc256f32fa53f9efd91af5c077b26f4d4 verde
- Leitura do CI: `gh pr checks 1012`, runs 46263657303 e 46263657243, headSha e75d6d3f, conclusion success; as 5 partes da suíte passaram, inclusive a 5/5, que antes falhava pelo A1.
- A1 da 1.ª rodada: test_afetados_catraca_custo.py:121 agora espera {"test_testes_tocados", "test_forge_testes"}; o LimiteLocal passa localmente e no CI.
- A2 da 1.ª rodada: `cita_o_nome` casa o nome seguido de ponto (sem `.py`) ou entre aspas, como palavra inteira. O teste de brinquedo cobre test_ab, o_test_a, test_a_b e test_a.py, que não casam, e tests.test_a, que casa. O teste real da MapaCobre afirma um mínimo (`rodados >= 1`, o LACOS do test_fechar_tmp).
- Mutantes rodados com `bin/forge-mutante --processos 1 --ids M7,M8`: M7 morreu (bin/forge-testes:436) e M8 também (bin/forge-testes:445). `--cobertura --base 7b2b563b`: as duas linhas de guarda novas estão cobertas por M7 e M8.
- Testes do diff rodados localmente: `tests.test_forge_testes`, `tests.test_testes_tocados.MapaCobreImportacaoEVarredura` e `tests.test_afetados_catraca_custo.LimiteLocal`: 14 testes, OK.
- Entregar da volta (E14.375): os commits 4d9f9527 e e75d6d3f cobrem os dois itens.

## Parecer
Aprovado. Os dois bloqueantes da 1.ª rodada foram resolvidos no delta, com teste de comportamento e um mutante por guarda, e o CI do head está verde. O A1 desta rodada é recomendado porque incluir módulo a mais no plano não esconde defeito, só custa tempo local. Ele vira cartão depois do merge.
