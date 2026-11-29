# Tempos do CI de PR (v048 E14.373, faixa do CI, cartão 1 de 3)

Meta do dono: PR típico em até 10 min. Medida pelo `gh run list` e pelo `gh api .../jobs` (ci.yml, evento `pull_request`).
Duração do run = `updatedAt - startedAt` (inclui a espera dos jobs na fila dentro do run).

## ANTES (runs de PR criados desde 2026-11-29 00:00 UTC, medido em 2026-11-29)
- 207 runs, 177 concluídos (136 verdes), 31 branches, 6,7 envios (heads) por branch em média, no máximo 18.
- Rodada completa: mediana 13,5 min, p90 23,8 min, pior 32,0 min. Meta de 10 min: fora.
- Rodadas por head: 1,00 (um run por envio; cada envio roda a suíte inteira, inclusive o que só traz parecer).
- Espera na fila (criação do job até o início, 772 jobs dos 60 runs mais recentes): mediana 92 s, p90 469 s, pior 982 s.
- Partes da suíte no 3.12 (mediana / pior, em min): parte 1 7,9 / 10,2; parte 2 6,6 / 8,7; parte 3 7,4 / 9,9; parte 4 6,5 / 8,7;
  parte 5 5,2 / 7,9. Os demais jobs ficam abaixo de 1 min (passos 0,3, instalação 3.14 0,5, pareceres 0,1, verificações 0,2).
- A suíte (5 partes em paralelo) é o caminho crítico: ~8 min de suíte mais a fila.

## Mudança
O passo `arvore` do ci.yml passa a dar `provada=true` também quando o envio de PR (base develop, mesmo repositório, evento
`synchronize`) só muda, desde o head anterior, pareceres `.md` de docs/reviews, qa, security ou devops (nome sem `_` no início, fora de
`ameacas/` e `aceites/`, e que nenhum arquivo de tests/ cita pelo caminho) e o run anterior do ci.yml (concluído) tem as 5 partes e o
teto de pulados em success e gravou o artefato `base-<BASE_SHA>` igual ao deste envio (a base vem do artefato que o próprio run gravou,
não de `pull_requests[].base.sha`, que a API dá do estado atual do PR). Os filtros da API estão em scripts/ci-reaproveita.py. As partes
e o teto pulam os passos; o job de pulados roda os testes que leem docs. Check exigido (`bateria`), catraca e pareceres seguem iguais.
Rótulo e descrição do PR já não disparam o ci.yml (só a catraca). Falha fechada: qualquer dúvida roda a suíte inteira.

## DEPOIS
Envio só de parecer (este arquivo, docs/devops, 73af0ffc sobre o head 3c0992b5 com a suíte verde), run 46291091410 do ci.yml, medido em 2026-11-29:
- O passo `arvore` reaproveitou o run verde do head anterior (base gravada em `base-<sha>-1`); as 5 partes saíram em 6 a 8 s cada
  (antes 5,2 a 7,9 min de mediana por parte) e o teto de pulados em 23 s; os testes que leem docs rodaram no job de pulados.
- Tempo de execução somado do caminho crítico: ~1 min (árvore 11 s, passos 20 s, parte mais lenta 8 s, teto 23 s), contra ~8 min de suíte.
- Duração do run: 9,7 min (17:42:24 a 17:52:06), dos quais quase tudo é fila de runner: os 6 jobs da suíte esperaram de 33 s a 241 s
  e o teto de pulados ainda esperou até o fim; fila é o que sobra de gargalo e não depende do workflow.
- Rodadas por head: 1 (um run por envio, mas sem a suíte). Um envio com código novo continua rodando a suíte inteira (parte
  `ReaproveitaSoDeEnvioSoDeParecer` do tests/test_ci_workflow.py).
- Ressalva: n = 1 run de parecer; a mediana do depois vem dos próximos envios só de parecer do PR e da develop.
