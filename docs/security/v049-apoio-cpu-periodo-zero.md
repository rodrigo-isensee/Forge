---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-apoio-cpu-periodo-zero
commit: ee6f1eb75938270fea83745790317577d31a0c3b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.844, PR 1296, E1.838)

Escopo: `399f3d81..ee6f1eb7`, `bin/forge_apoio_testes.py` (`limites_do_cgroup`, leitura de `cpu.max`), `bin/forge-testes` (linha do `MAPA`), `tests/test_apoio_testes_cgroup.py` e `tests/test_testes_tocados.py`. Os commits seguintes do remoto (`0de47c86`, `eac35cf2`, `c77c44f8`) só trazem os pareceres de review e QA: o código revisado é o mesmo do head atual.

## Gatilhos
Gatilhos: nenhum item da lista do `R-SEGURANCA` (nenhum caminho de `PROTEGIDOS`, de `hooks/`, do CI ou de regra); parecer pedido pelo brief por tocar o semáforo de testes (`R-TETO`).

## Achados
- A1 (recomendado) bin/forge_apoio_testes.py:43 · não explorável: cota com mais de 308 dígitos (10**309 1) estoura a divisão em OverflowError, fora do except (ValueError, IndexError) e do except OSError de scripts/suite-paralela.py:240; o kernel não escreve esse valor e mudar FORGE_CGROUP já é controlar o processo. Vira cartão.

## Sondas

## Detalhe dos achados
**Conferido (o que o brief pede):**
- Não derruba: período 0, `0 0`, cota ou período negativos, `max 100000`, vazio, um campo só, bytes fora de UTF-8 (UnicodeDecodeError é ValueError) e `9 1e3` dão `None`, sem exceção (sonda local sobre o head, temporários em scratchpad). Os 8 casos de `tests/test_apoio_testes_cgroup.py` passam localmente.
- Não infla: `cpus` só chega ao semáforo por `nucleos()` em `scripts/suite-paralela.py:245`, `min(nos, cpus or nos)`; cota enorme dentro do limite do float (10**308), dígitos de outra escrita ou `1_000` dão número positivo, cortado pelos núcleos do nó. `None` cai no nó. O teto de memória (`[0]`, `[1]`) não foi tocado.
- MAPA: a linha nova de `bin/forge-testes:243` só acrescenta `test_apoio_testes_cgroup` ao plano de quem toca `bin/forge_apoio_testes.py`; nada sai do plano e nenhum outro padrão muda. `tests/test_testes_tocados.py:787` prova a inclusão (`PlanoAfetados` verde localmente).

**A1:** evidência `bin/forge_apoio_testes.py:43` (`round(cota / periodo)`) e `scripts/suite-paralela.py:237-241` (só captura OSError); sonda local `cpu.max` = `1` seguido de 309 zeros e ` 1` dá `OverflowError: integer division result too large for a float`, no head e na base `399f3d81` (pré-existente; a linha mudou no delta). Caminho de ataque: nenhum realista, o `cpu.max` real vem do kernel, que limita a cota, e a raiz alternativa vem de `FORGE_CGROUP`, que só quem já roda o processo define. Severidade: informativa. Correção mínima: acrescentar `OverflowError` ao `except` da linha 45 (ou dividir inteiro, `cota // periodo` com arredondamento) e um caso no teste novo. Esforço P. Dono: autor da E1.838.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sonda local com a biblioteca padrão; varredura de segredo não se aplica (o diff não traz configuração nem credencial). A suíte inteira é a do CI do PR 1296.
