---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-recusa-pr
commit: cd4eadc7a21148819ff226a1858165e21896c860
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · agregado pela leitura única statuses_de (C2A-RECOMENDADOS, E14.97, PR #982)

1ª rodada completa (E14.102), diff 0885e4f8..cd4eadc7: `bin/forge_pareceres.py` (+3/-6), 1 teste, 1 spec nova de mutantes, M6 e M27 de duas specs antigas realinhados e o fragmento do changelog.

## O que foi lido
- `agregado` deixa a leitura própria (`gh api --paginate --slurp` com `{owner}/{repo}`, que o `gh` resolve e que `GH_REPO` desvia) e passa a usar `statuses_de(raiz, repositorio_do_remoto(raiz), sha)`, a mesma leitura do `ler` e do `pr` (M18.1, M19.1). Mesma checagem de páginas, mesmo filtro de item que não é objeto, mesma lista; para entradas válidas o resultado é igual. A recusa de resposta ilegível passa a ser a do `statuses_de` (`statuses de <sha7> ilegíveis (M19.1)`), como o brief pede.
- Caminho de recusa novo: nenhum. `repositorio_do_remoto` já era chamado por `contas_aceitas` na mesma linha, então `origin` fora da forma já recusava antes. No `publicar`, a chamada fica dentro do mesmo `try` que junta o "já gravado".
- O A2 do C2A (número de PR inválido como Recusa) já está na base (#947, `str(int(pr))` dentro do `try` que converte `ValueError`); o changelog diz isso, sem código duplicado.
- Teste novo `Agregado.test_le_pela_leitura_unica_no_repositorio_do_origin`: confere a chamada exata com `--hostname github.com` e `repos/dono/repo/...`; o M1 restaura a leitura antiga e morre por ele.
- Specs: M6 e M27 seguem a guarda e o filtro para dentro de `statuses_de` (linhas 229 e 231); as duas isentas apontam linhas da base (169 e 171) que saíram, com o mutante que as cobre agora.
- Tamanho (H1): 3 linhas de código, um comportamento.

## Verificação local (só o diff)
- `python3 -m unittest tests.test_forge_pareceres`: 157 testes, OK.
- `bin/forge-mutante --processos 1`: M1 (v048-pareceres-recusa-pr) morreu em :168; M6 (v0481-g2-1-publicar) morreu em :229; M27 (v0481-g2-1-publicar-5) morreu em :231, por erro, como antes do diff (o item `5` quebra no `s.get`).
- `bin/forge-mutante --cobertura --base 0885e4f8`: nenhuma linha `sem mutante`; as duas isentas de :169(base) e :171(base) e as duas specs editadas. `--conferir --base 0885e4f8`: trechos no lugar.
- CI do head: run 46192570395 (headSha cd4eadc7, conclusion success), suíte 5/5, bateria (passos, python 3.14, verificações longas) e instalação verdes. `catraca` e `catraca (conferência)` vermelhos só pelo rótulo `afrouxa-regra` do dono (R-CONFORMIDADE, mudança em `bin/forge_pareceres.py`), que espera rótulo e fica fora da leitura.
- ci: cd4eadc7a21148819ff226a1858165e21896c860 verde

## Parecer
Aprovado: o agregado passa a ler os statuses pela leitura única do `origin`, sem segunda leitura paginada e sem caminho de recusa novo; resultado igual para entradas válidas, teste e mutante provam a troca, e os mutantes antigos seguem a guarda para onde ela foi. Falta só o rótulo do dono para a catraca, que não é deste parecer.
