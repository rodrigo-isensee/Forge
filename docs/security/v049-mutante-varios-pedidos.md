---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-varios-pedidos
commit: b2c24cd9bb5fb388b270d647f7531c195521b3bf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (PR 1366, E1.1210)

- ci: b2c24cd9bb5fb388b270d647f7531c195521b3bf verde

Gatilhos: controle do Forge (bin/forge-mutante, prova de mutação que o `forge-check entrega --mutantes` lê), afrouxa-regra (retira a recusa de pedidos diferentes).

Escopo lido: o diff 9e5c478d..b2c24cd9 (bin/forge-mutante, tests/test_forge_mutante.py, as três specs, o fragmento do changelog), o leitor do log em bin/forge-check:4341-4381 e o log do autor.

## Conferência pedida no brief
- **Id repetido no mesmo pedido:** segue recusado; o agrupamento por `pedido_da_spec` (bin/forge-mutante:519-521) é o mesmo da execução (bin/forge-mutante:1447-1450, mesmos `args.spec`), e cada rodada tem o seu `mkdtemp`, então o mesmo id em pedidos diferentes não colide nas cópias. Mutantes M1 (v049) e M2 (lote) cobrem a linha 521; `--conferir --base` no head: trechos no lugar.
- **Spec inválida:** `validar_specs` roda sobre todas antes da 1.ª rodada (bin/forge-mutante:1724); uma inválida segue barrando todas.
- **rc combinado:** `max` sobre todas as rodadas (bin/forge-mutante:1450) consome o gerador inteiro, 2 > 1 > 0; o log recebe um `rc=` só, depois de todas (bin/forge-mutante:1270). O vazio do `max` não ocorre: `escolher` e `dirigir` saem 2 antes quando nada sobra.
- **Esconder pedido na entrega:** não acha caminho. O leitor exige `rc=0` na última linha (bin/forge-check:4355), toda linha `pedido=` dentro das specs da branch e o `spec=<sha256>` de cada spec da branch (bin/forge-check:4379), e recusa `só os ids:` e `base= mb=`, os únicos que pulam um pedido inteiro. Exceção não tratada numa rodada sai sem `rc=` e o log não passa.
- **M1 e MD13 retirados:** o `if len(por_pedido) > 1` que guardavam saiu do código (isenta na spec nova). A guarda que o substitui, o rc combinado, ficou sem mutante: A1.

## Achados
- A1 (recomendado) bin/forge-mutante:1450 · o rc combinado não tem mutante, e o teste só põe o sobrevivente no último pedido: trocar o max pelo rc da última rodada passa nos testes novos e dá rc=0 com sobrevivente no 1.º pedido, log que a entrega aceita

## Sondas

## Detalhe dos achados
**A1.** Evidência: bin/forge-mutante:1450 (`max` do rc), tests/test_forge_mutante.py:673-687 (pedido `y`, o que sobrevive, é o último da linha de comando), tests/mutantes/v049-mutante-varios-pedidos.json (M1 e M2, nenhum na linha 1450). Sonda em cópia descartável do head: a linha 1450 trocada por `return [principal(g, sha, prazo, processos) for g in grupos.values() if any(d["mutantes"] for _, d in g)][-1]`; os dois testes novos de Execucao passam (`Ran 2 tests ... OK`). Com o sobrevivente no 1.º pedido (`y.json` com `para="x > 9"`, depois `x.json` com o mutante que morre, `--log`): o head dá rc 1 e `rc=1` no log; a cópia mutada dá rc 0 e `rc=0` no log. O código do head está certo; falta a prova que barra a regressão. Caminho: uma mudança futura na combinação (atalho na 1.ª rodada boa, `[-1]`, `any`) passa no CI, e uma entrega com sobrevivente num pedido que não é o último fecha a prova de mutação com rc 0, pois o leitor só olha o `rc=` final. Severidade: média (controle do Forge, regressão silenciosa da prova). Correção mínima: (1) no teste de tests/test_forge_mutante.py:673, ou num novo, pôr o pedido com sobrevivente antes do que mata tudo e conferir `returncode == 1` e `rc=1` no log; (2) em tests/mutantes/v049-mutante-varios-pedidos.json, um M3 com `de` = a linha 1450 inteira e `para` = a forma `[...][-1]` acima, testes = o teste do item 1. Esforço: P. Dono: o autor do PR (dono do bin/forge-mutante). Volta e é corrigido antes do merge (`R-SEGURANCA`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `forge-mutante --conferir --base` no head e testes em cópia descartável em $TMPDIR; suíte inteira pelo CI do head (linha `ci:` acima). Varredura de segredo não se aplica (diff sem credencial nem configuração).
