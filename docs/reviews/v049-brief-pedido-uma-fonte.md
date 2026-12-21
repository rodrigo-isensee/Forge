---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-pedido-uma-fonte
commit: ce2e22fd76bd78a3134cf3e6a88cde873bed5e6e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3046, PR 1614, BRIEF-PEDIDO-UMA-FONTE)

Escopo lido (1.ª rodada): `c59d4c9bf..ce2e22fd7`, dois commits (`c2f87a99e` código e teste, `ce2e22fd7` mapa do `forge-testes`): `bin/forge-check` (1 linha em `montar_brief`), `bin/forge-testes` (mapa `FORGE_CHECK`), `tests/test_brief_pedido_uma_fonte.py` (3 casos), `tests/mutantes/v049-brief-pedido-uma-fonte.json` (2 mutantes), `changelog.d/v049-brief-pedido-uma-fonte.md`. Classe C.

## Achados

- A1 (recomendado) bin/forge-check:7017 · `briefs_em_voo` filtra por `Pedido: <argumento>`; com `id:` diferente do nome do arquivo (fora do modelo), o brief gerado agora traz o `id:` e sai do filtro. Caso anômalo, sem gatilho no uso normal; cartão se quiser alinhar. Teste de negócio: não.

## Sondas

## Parecer
Aprovado. Conferências:
- Requisito (E1.3034): o cabeçalho `Pedido:` usa `id_impresso`, a mesma variável do `comece por`, das `decisões:` e do `forge-fechar`, já saneada pelo `valor_de_shell_seguro` (PREENCHER fora da forma). Nem mais nem menos: uma linha de código.
- Consumidores do `Pedido:` (grep em `bin/`): `mesmo_pedido` (`bin/forge-check:3439`) já compara com o `id:` (`pedido_id`), então a mudança alinha gerador e leitor; `forge_governanca.py:565` só agrupa tokens por pedido. Só o A1 fica fora, em caso fora do modelo.
- Teste novo: `python3 -m unittest tests.test_brief_pedido_uma_fonte` 3 OK. Mutantes da spec aplicados à mão no head (o `forge-mutante` local recusou por carga da máquina, semáforo): volta ao argumento derruba 2 testes; `id:` cru derruba o caso fora da forma; arquivo restaurado (`git status` limpo). A spec bate com a linha atual (AR-12 conferido). O teste roda em processo, com `HOME` isolado e `gh`/git falsos por `mock` (AR-4 sem alcance).
- Mapa do `forge-testes`: o módulo entra em `FORGE_CHECK`, onde estão os outros testes do `brief gerar`.
- Tamanho (H1): 1 linha de código, um comportamento.
- Afrouxa-regra: o título não traz a marca e a catraca (conferência) está verde. Afrouxamento real: não; a guarda fica mais estrita (o argumento cru não chega mais ao cabeçalho).
- Mutação das specs do diff e suíte inteira (partes 1 a 10) verdes no CI do head.

- ci: ce2e22fd76bd78a3134cf3e6a88cde873bed5e6e verde
run 50600102892, `gh pr checks 1614` verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam os pareceres e o dono.
