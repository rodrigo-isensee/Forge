---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-promover-1c-lista-unica
commit: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.408, código do E1.401, FECHAR-1C-LISTA-UNICA PR A, PR 1213)

## Gatilhos
Gatilhos: controle da promoção (passo 1c do forge-fechar, `promover-homolog --conferir-ref`), classe C.

## Achados

## Sondas

## Detalhe dos achados
Diff lido: `9329ef08..bb3383ac` (um commit). Os commits por cima (`ef26f1bb` review, `1cf16233` QA) só tocam `docs/reviews/` e `docs/qa/`.

- **afrouxa: não.** Antes, a primeira conferência que falhava saía com rc 1; agora cada uma roda num passo isolado (`scripts/promover-homolog.py:216-220`), toda `SystemExit` capturada conta 1 falha (até uma saída 0 futura contaria falha, mais fechado que o desenho) e, com falhas, o fim imprime `conferir-ref: N problema(s); não promovível` e devolve 1 (`:221-223`), que `principal()` passa ao `sys.exit` (`:456`) e o `main()` (C-3, `:429`) mantém em 1. A linha `promovível para a homolog` e o rc 0 só saem com zero falhas. Nenhum caminho sai com rc 0 com problema.
- **Exceção que não é `SystemExit`** num passo sobe fora do laço e cai no `except Exception` do `main()` (`:435`): rc 1, sem a linha de contagem. `KeyboardInterrupt` não é capturado pelo laço e sai com rc diferente de 0. Lista incompleta nesses casos, nunca rc 0.
- **Release pela versão do sha** (`:211`): `versao_de(sha)` é o valor que `conferir_versao` devolvia no sucesso, então o caminho verde não muda. Com `plugin.json` ilegível no sha, `versao_de` dá `0.0.0`: diferente da base, entram a retro e o forge-check contra a main, que também falham (mais causas, rc 1); igual à base só se a base também for ilegível, o mesmo de antes. Versão menor que a da homolog: `conferir_versao` para e os passos de release rodam com causas inúteis (A1 recomendado do review); custo de tempo, não abertura.
- **Execução em mais casos:** a retro e o forge-check contra a main passam a rodar também depois de uma falha anterior. Ambos vêm do diretório do próprio script (`FORGE_ERROS`, `FORGE_CHECK`, `:50-51`), que o forge-fechar carrega da cópia conferida, não da árvore da branch; a árvore do sha segue lida só por `git show` e `git ls-tree`. Nenhuma confiança nova.
- **Prazo:** o pior caso segue limitado pelo `timeout 300` do 1c; o 124 para o fechamento (falha fechada).
- **Modo de promoção:** `promover()`, `conferir_ref_e_versao` e `main()` fora do diff; só `conferir_ref` mudou.
- **forge-fechar:** não tocado; segue rodando o promover do próprio diretório pelo blob conferido contra a `origin/develop` (`bin/forge-fechar:444`, `:492`, `:1455`) e decide só pelo rc (`:1456`).
- **Testes:** A1-A4 de `ConferirRefListaUnica` (`tests/test_promover_homolog.py:656-698`) afirmam rc 1, as causas no stderr e a contagem; o A3 prova que a falha só no último passo também dá rc 1. Mutantes da spec nova (A-M1..A-M4) e os realinhados (z075 M4/M5, v048-erros-p4 M3) conferidos por leitura: âncoras únicas no arquivo e o `para` dá código válido; não rodados aqui (rodam no CI diário).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, grep e os testes afetados; nenhuma varredura externa, nenhum mutante nesta máquina.

- ci: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad verde
- detalhe: check-runs do bb3383ac pela API do GitHub, todos success ou skipped (suíte 1-10/10, bateria, catraca, instalação).
- suíte: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad rc=0 módulos=test_promover_homolog,test_fechar
- detalhe: `python3 -m unittest tests.test_promover_homolog` 64 OK; `tests.test_fechar` 116 OK, na cópia de revisão.
