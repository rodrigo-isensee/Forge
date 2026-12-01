---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-suite-10-partes
commit: c547c03a918f52a1750c411f243e61a8ed712078
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-01
---
# Parecer de devops: v048 (#1085, suíte em 10 partes pelo tempo real, E14.984)

Gatilho: `.github/workflows/ci.yml`. Diff contra a `develop`: o workflow só troca 5 por 10 (matrizes `partes-doze` e `rapida-partes-doze` com `parte: [1..10]`, `--parte "$PARTE/10"`, `--somar-pulados 10`, nomes e rótulos `/10`), mais comentários; o resto são pesos, testes e mutantes.

## Conferido
- Agregador `bateria` (`ci.yml`, job final): `needs` inalterado (`bateria, pareceres, verificacoes, partes-doze, pulados-doze`); `partes-doze` é a matriz inteira, então `needs.partes-doze.result` só é `success` com as 10 pernas verdes (com `fail-fast: false`, perna vermelha, pulada ou cancelada reprova). `always()` e a exigência de `success` seguem. O agregador `rapida` (push na develop) exige `rapida-partes-doze` e o teto do mesmo jeito.
- Reaproveitamento: `verdes = 11` (10 partes mais o teto de pulados) no CI-SEM-REPETIR, coerente com a matriz nova; erro aqui falharia fechado (a suíte roda de novo).
- Teto de jobs do `test_catraca`: a lista de `timeout-minutes` (14 jobs) não muda; matriz não cria job novo no YAML, e a contagem de `always()` (3 jobs) segue igual.
- Custo (`R-CUSTO`): 14 jobs com `runs-on: ubuntu-26.04` (runner gratuito), nenhum runner, serviço, cache ou artefato novo. Soma de minutos das partes praticamente igual: 5 partes (push na develop, run 46564060657) 39m27s; 10 partes (run 46576435512) 39m57s.
- Tempo do maior job: antes 9m58s (parte 4/5, run 46564060657 em 641b539); depois 5m23s (parte 7/10, run 46576435512 em c547c03). Queda de cerca de 46%. O desequilíbrio persiste (mínimo 2m50s), mas o teto de 20 min por parte tem folga larga.
- `R-MAIN`, `R-VERIFY`: nada escreve na `main`, sem `continue-on-error`, `[skip ci]` nem teste pulado; ações fixadas por SHA, `permissions` e `timeout-minutes` intactos.
- `actionlint`: não rodei nesta estação; a suíte lê o YAML no CI e passou.
- CI do Revisar-sha (`gh pr checks 1085`): 10 partes, teto de pulados, bateria (passos, pareceres, verificações longas, python 3.14), instalação e árvore verdes; `bateria` e `catraca` esperam o parecer e o rótulo do dono (R-CONFORMIDADE), fora do veredito.
- ci: c547c03a918f52a1750c411f243e61a8ed712078 verde
