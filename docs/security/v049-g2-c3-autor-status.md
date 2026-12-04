---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c3-autor-status
commit: 0827188d7f7467f5aaecfdb448057b57c8463e8b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.123, PR 1170, corte C3 do G2, M9.3)

Gatilhos: controle de portão no `bin/forge-check` (leitura do status de parecer, `publicado_no_pr`).

- ci: 0827188d7f7467f5aaecfdb448057b57c8463e8b verde

CI run 47266694737 success (suíte 10/10, instalação, baterias) e Catraca run 47266694824 success, os dois no head 0827188d. Pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)", que esperam os pareceres e o dono.

## M9.3: o autor do código não aprova a si mesmo pelo status
- Onde entra: `bin/forge-check:2359-2361`, depois de `veredito_do_parecer`. Status que não passa em `status_do_conferido` reprova com `autor:` (o `agregar` herda e fica `pending`).
- Autores: `bin/forge-check:2371-2375`. Usa os mesmos `autores_da_volta` do E50.6 (briefs selados de código da branch e do pedido). Com o papel do tipo fora dos autores, vale como antes.
- Falha fechada: `:2371-2372`. Sem pedido legível, devolve False. Com autores vazios (sem brief, ou selo que não confere), cai no caminho do conferido (`:2374`), nunca no "vale".
- Amarra do sha256: `:2376-2379`. O sha256 da descrição tem de ser o do texto normalizado (a mesma `normalizar` do `publicar`, `bin/forge_pareceres.py:31`) de um arquivo da pasta do tipo no último `parecer conferido` do Histórico. Esse sha256 já foi conferido contra o comentário (`bin/forge_pareceres.py:199`). O frontmatter do comentário já amarra commit, branch, pedido, tipo e veredito (`:201-204`, M8.1). Por isso a checagem de `branch:` no conferido é redundante: o texto conferido de outra branch ou de outro commit não passa no M8.1. P ilegível fica fora de `ultimos` (falha fechada). Blob ausente dá o sha256 do texto vazio, que nenhum comentário íntegro tem.
- Testes: `tests/test_forge_pareceres.py:996-1021` (autor sem conferido reprova, com conferido passa, papel não autor passa, outro texto ou outra pasta reprova, sem autores legíveis só o conferido vale) e `:1299-1304` (agregado `pending`). Rodei os 4 aqui: OK.
- Mutantes: `forge-mutante --processos 1 tests/mutantes/v049-g2-c3-autor-status.json` com carga 6,40. Os 7 morreram: a ligação em `:2359`, o pedido ausente em `:2371`, os três de autores em `:2374`, a pasta em `:2378` e o sha256 em `:2379`.

## Achados

## Sondas

## Detalhe dos achados
Sem achado no delta. Um ponto conferido sem achado, fora do delta: `ultimos_do_historico` (`bin/forge-check:2828`) liga a P todo arquivo de `P^1..P`, não só o que a linha do Histórico nomeia. Num `parecer conferido` que é merge, o lado trazido entra no mapa, também o texto que o autor deixou na pasta. O E50.6 (`parecer_trazido`) já herda o mesmo comportamento. Para explorar, outro portão precisaria fazer um merge sem rebase, e o envio de parecer manda `pull --rebase`. O autor sozinho não provoca isso, então vai a ideias (ordem do dono), não a achado.

## Riscos aceitos e ferramentas
Sem risco aceito. Rodados aqui: os 4 testes novos e o forge-mutante da spec do item, com carga abaixo de 8. A suíte inteira não rodou aqui (ordem do dono): vale o CI do head. As ferramentas de segredos e de workflow da skill não estão no PATH (lacuna). Nada no delta as pede.
