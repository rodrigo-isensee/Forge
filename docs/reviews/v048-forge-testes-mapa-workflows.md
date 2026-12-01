---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-mapa-workflows
commit: 4d3ac7c97c07383f0cfbf4354b0e3466cfd9586f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.914, PR 1070, 1ª rodada no head 4d3ac7c9)

Escopo lido: `git diff ed37f103..4d3ac7c9` (Base-sha do brief): `bin/forge-testes` (+19), `tests/test_testes_tocados.py`, `tests/mutantes/v048-forge-testes-mapa-workflows.json`, `changelog.d/v048-forge-testes-mapa-workflows.md`. Itens: E14.789 (FORGE-TESTES-MAPA-WORKFLOWS) e a volta E14.819.

## Verificação
- ci: 4d3ac7c97c07383f0cfbf4354b0e3466cfd9586f verde
- Fonte do CI: `gh pr checks 1070` no head 4d3ac7c9: suíte 1/5 a 5/5, bateria (passos, python 3.14, verificações longas), instalação, catraca (conferência), teto de pulados e árvore já provada em `pass`; `bateria (espera parecer)` pendente pelo parecer.
- Testes do diff, à mão: `python3 -m unittest test_testes_tocados.Mapa` (em `tests/`) · 20 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-forge-testes-mapa-workflows.json` · os 10 mutantes do arquivo morreram (guardas em bin/forge-testes:383, 434, 444, 447, 448 e 449).
- Cobertura das guardas: `bin/forge-mutante --cobertura --base ed37f103` · linhas 383, 444, 448 e 449 cobertas.
- Tamanho (H1): 19 linhas de código, um comportamento; dentro do teto.
- Conflito com os outros PRs que tocam `bin/forge-testes`: `git merge-tree --write-tree` do head com #1067 (405b018a), #1075 (3c689935) e #1082 (41077fcf) sai 0 nos três; os trechos deles ficam em `FORGE_CHECK`/`REAPROVEITAM_O_LOTE` (#1067) e em entradas do `MAPA` para `bin/forge_erros.py` (#1075) e `hooks/recibo.py` (#1082), sem casar `.github/workflows/`. Sem conflito textual nem de comportamento.

## Leitura (checklist)
1. Escopo: o pedido manda mapear para os testes que leem `.github/workflows/`. O mapa acha quem cita o nome, os dois de `LEEM_OS_JOBS` e quem varre a pasta no próprio módulo; deixa de fora quem a varre por um script (A1).
2. Regras: fragmento em `changelog.d/`, `CHANGELOG.md` intocado; falha fechada para workflow sem leitor mantida (`if lidos else None`).
3. Legibilidade: função curta, docstring diz as três fontes do plano.
7. Testes: fixture em árvore temporária cobre leitor pelo nome, varredor, varredor de outra pasta, `LEEM_OS_JOBS` ausente e só-varredor; nenhum caso do leitor por script.
9. Commits: feat, fix e test coerentes, mais o merge da `develop`.

## Achados
- A1 (bloqueante) bin/forge-testes:435 · test_validar_yaml_workflow (valida o YAML de todo workflow pelo scripts/validar-yaml-workflow.py:67, que varre a pasta) sai do plano de todo workflow; na base o diff ia à completa e o rodava. Some-o ao plano (ex.: ao lado de LEEM_OS_JOBS) com teste.
- A2 (recomendado) changelog.d/v048-forge-testes-mapa-workflows.md:2 · o texto cita só os leitores pelo nome e os dois dos nomes de job; falta o varredor da pasta (E14.819) e, depois do A1, o leitor por script.

## Sondas
- S1 · bin/forge-testes --listar .github/workflows/ci.yml | grep -c validar_yaml · espera: 1 (o teste que valida o YAML dos workflows no plano) · obtido: 0 (plano dirigido sem test_validar_yaml_workflow)

## Parecer
Reprovado. A1: o pre-push com `FORGE_PREPUSH_SUITE=afetados` e a suíte do item (V2) usam este plano; um workflow com YAML quebrado (o caso do #929) passa local e só cai no CI, que gasta um run (`R-CUSTO`). Antes do PR, o diff de workflow ia à suíte completa e pegava. Sugestão: constante com os módulos que leem a pasta por script (hoje `test_validar_yaml_workflow`), somada como `LEEM_OS_JOBS`, com o caso no `test_workflow_roda_so_os_testes_que_o_leem` e mutante da nova linha. A2 vira cartão se não entrar na volta.
