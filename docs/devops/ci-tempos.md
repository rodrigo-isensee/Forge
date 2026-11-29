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
`synchronize`) tem a árvore de código idêntica à do head anterior (`git diff --quiet ANTES HEAD` fora de docs/reviews, qa, security,
devops e pedidos) e o run anterior do ci.yml (concluído, mesma base) tem as 5 partes e o teto de pulados em success. As partes e o
teto pulam os passos; o job de pulados roda os testes que leem docs. Check exigido (`bateria`), catraca e pareceres seguem iguais.
Rótulo e descrição do PR já não disparam o ci.yml (só a catraca). Falha fechada: qualquer dúvida roda a suíte inteira.

## DEPOIS
(a medir num envio só de parecer, depois do PR.)
