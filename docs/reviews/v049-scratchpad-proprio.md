---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-scratchpad-proprio
commit: b20645541b454272a933125863fc57cd7178ad1d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, PR 1547 (issue 1514, pasta própria no scratchpad)

Etapa E1.2446 (cobre o código da E1.2441, corte C12). Lido o diff `e0218fbe..b2064554` (`bin/forge-check`, `bin/forge-testes`, `tests/test_brief_scratchpad_proprio.py`, `tests/mutantes/v049-scratchpad-proprio.json`, `changelog.d/v049-scratchpad-proprio.md`).

## Achados
- A1 (recomendado) bin/forge-check:11934 · a pasta usa o tipo da etapa (`codigo`, `review`), não o id coberto: dois autores de código em paralelo no mesmo pedido recebem a mesma `v049-codigo`, o caso da issue 1514. Segue o C12 ao pé da letra; usar o `Cobre` (`v049-E1.2441`) fecha o caso.
- A2 (recomendado) bin/forge-check:11424 · o aviso de `interpolacao_segura` diz "PQ do executor não gerado" também quando quem cai é a linha do scratchpad; um parâmetro com o que deixou de sair deixa o aviso certo.

## Sondas

## Parecer
**Aprovado.** Faz o que a etapa pede, nem mais: `montar_brief` acrescenta ao `## Ler` a linha `- scratchpad: use só a pasta <pedido>-<etapa> ...` só com etapa, só em código ou nas etapas de parecer (`ETAPAS_DE_PARECER`), e só com a pasta na forma fechada (`interpolacao_segura`, G-5); o pedido passa antes pelo `sem_controle` (commit b2064554). Sem etapa, `ato-github`, `merge-integracao` (ramo próprio) e pedido fora da forma ficam sem a linha.

- Tamanho: 3 linhas de código em `bin/forge-check` e 1 em `bin/forge-testes` (registro do módulo novo no `FORGE_CHECK`), um comportamento só, dentro do H1.
- Guardas do diff: uma linha (`:11935`), com 4 mutantes em `tests/mutantes/v049-scratchpad-proprio.json` (forma fechada, sem etapa, código, parecer), cada um com teste do ramo de falha; job `mutação (specs do diff)` verde no head.
- Testes novos rodados à mão: `Ran 5 tests in 0.132s OK`.
- Falha da parte 5/10 (run 49690336400): é do runner, não do PR. `test_cobertura_por_operando.CustoECache.test_janela_limita_a_comparacao_de_filhos` caiu só no teto de relógio (`22.29 not less than 20`, `tests/test_cobertura_por_operando.py:395`); a asserção de custo (contagem de `ast.dump`) passou. O teste exercita `bin/forge-mutante`, que o diff não toca; aqui rodou em 10,9 s (user 4,0 s, carga 6,5). Rerun só dos jobs que falharam, motivo: teto de relógio estourado pelo runner (R-CUSTO); no rerun a parte 5/10 passou (job 153079561533, 4m34s) e o run fechou verde.

- ci: b20645541b454272a933125863fc57cd7178ad1d verde
