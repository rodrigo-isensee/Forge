---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-h10-ligacao-voltas
commit: 133d6b3ba7d71cbf0e100539b2db8d7bedb2904d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (PR 1497, ligação do H10 às voltas, E1.2294)

Gatilhos: controle do Forge (bin/forge-check tocado; a catraca pede o rótulo de afrouxamento pelo caminho).

## Escopo lido
Diff do head 133d6b3b contra a develop (base 80ee33d4; a develop entrou por merge, sem conflito): `bin/forge-check` (+2/-1), `bin/forge_voltas.py` (+32), `bin/forge-testes` (uma linha no mapa FORGE_CHECK), os testes `tests/test_voltas_entrega.py` e `tests/test_voltas_entrega_ligacao.py`, as duas specs de mutação e o fragmento de changelog.

## Afrouxa algo de controle? Não.
- `bin/forge-check:7604-7605`: a única mudança é acrescentar duas entradas ao dicionário de contexto que `ctx_das_voltas` passa a `forge_voltas` (a constante `COLUNAS_NA_DEVELOP`, já existente em `bin/forge-check:7581`, e a função `tempo_ativo` de `forge_medidas`, só de cálculo). Nenhuma guarda, regra, lista de bloqueio, código de saída ou caminho de decisão muda; o `forge-check` não ganha nem perde subcomando, opção ou recusa.
- `ctx_das_voltas` só alimenta `forge-check voltas` e `forge-check esperas` (`bin/forge-check:7610`, `bin/forge-check:7777`), relatórios só de leitura (estão na lista do papel `aq` em `hooks/conformidade.json:125`). Nenhum hook, portão ou workflow lê a saída de `voltas` para decidir; procurei os consumidores em `bin/`, `hooks/`, `.githooks/` e nos workflows.
- `bin/forge_voltas.py:221-229` e `:372-373`: a linha nova `voltas: <pedido> entrega: ...` só sai com `--tempo`; é métrica impressa, sem escrita em arquivo nem efeito em gate.
- `bin/forge_voltas.py:169-177` e `:194-197`: o endurecimento E1.2242 c fecha o desvio da medida por forma não ASCII do ID da parte (dígito de outra escrita, largura total, hífen Unicode, espaço de largura zero): a parte com cara de parte fora da forma ASCII exata derruba a entrega em `nao-medido`, em vez de sumir da soma. O ID estranho sai escapado em ASCII visível (`_escapada`), então nenhum nome de cartão injeta quebra de linha nem imita outra linha `voltas:` da saída. É restrição a mais, não a menos. A regex é linear (`re.escape` + `-p\d+` em `fullmatch`), sem retrocesso explosivo.
- `bin/forge-testes`: a linha acrescenta `test_voltas_entrega_ligacao` ao mapa que liga `bin/forge-check` aos testes afetados; aumenta a cobertura do envio com `afetados`, não remove nada.

Conclusão para o rótulo: o gatilho da catraca é de caminho (`bin/forge-check` mudou); no mérito, nada de controle afrouxa. A mudança é de métrica e de contexto, e o único trecho de validação acrescentado é mais estrito.

## Detalhe dos achados
Sem achado. Observação sem caminho de ataque (não é achado): `ctx_das_voltas` passa a importar `forge_medidas` também para `esperas`, que não usa `tempo_ativo`; se o módulo faltasse ao lado do `forge-check`, `esperas` sairia rc 2 com a mensagem de módulo ausente (`bin/forge-check:13032`). O módulo vai no plugin, como o próprio `forge_voltas`; falha fechada de um relatório, sem efeito em controle.

## Provas
- CI do head 133d6b3b: suíte 10/10, bateria (passos, verificações longas, pareceres, python 3.14), instalação, mutação das duas specs do diff, teto de pulados e árvore provada, todos verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
- Testes do diff rodados na cópia de revisão: `tests.test_voltas_entrega_ligacao` e `tests.test_voltas_entrega`, 23 testes, OK; o caso das formas não ASCII com quebra de linha prova o escape (`tests/test_voltas_entrega.py:141-143`, `tests/test_voltas_entrega_ligacao.py:70-71`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, busca de consumidores, os testes do diff e o CI do PR. Varredura de segredos não aplicável ao diff (sem configuração nem credencial tocada).
