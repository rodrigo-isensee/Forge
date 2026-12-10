---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-placar-recusa-folga
commit: d2b5c0577eb34c95f18a2c2c3553781100bb2b8a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.897), PR 1298, revalidação (volta 1) da recusa por folga no placar

## Gatilhos
Gatilhos: controle que analisa entrada (o placar classifica a saída do forge-mutante como recusa ou falha)

Delta lido (`forge-check parecer delta`): `685264f3..d2b5c057`; no domínio, `scripts/placar-mutacao.py` (a função `linha_de_recusa`) e `bin/forge-testes` (o mapa de `bin/forge-mutante` passa a rodar `test_placar_recusa_folga`). A rodada anterior fica no git (`7328b509`).

CI do head: run 47921292249 em `d2b5c0577eb34c95f18a2c2c3553781100bb2b8a`, `completed success` (suíte 1..10/10, baterias, instalação, catraca); só a `bateria (espera parecer)` aguarda este parecer. Teste do item rodado à parte: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_placar_recusa_folga`, 7 OK.

## Achados anteriores
- A1 (bloqueante) fechado: `scripts/placar-mutacao.py:95` só aceita a linha que começa com `forge-mutante: ` e termina em `Nada foi executado.` ou traz `Nada foi executado; tente de novo`. A sonda S1 refeita no forge-mutante real dá rc 2 e causa `None` (vai a `falhas=`). As linhas `  - <problema>` da spec inválida nunca começam com o prefixo, e o executor sai em repr (`bin/forge-mutante:364`), que escapa toda quebra que o `splitlines` reconheceria.

## Delta
Sem furo novo. As linhas do forge-mutante que casam com o novo filtro e são alcançáveis pela chamada do placar (sem `--ids`, `--log`, `--base` nem `--rev`) são só as recusas legítimas de `bin/forge-mutante:1511-1513` (árvore suja; os nomes vêm de specs já restritas a `[A-Za-z0-9._-]`) e `bin/forge-mutante:1526` (sem a vez). A `spec ilegível` (`bin/forge-mutante:1488`) termina em `)` e não casa. Entradas forjadas conferidas: `  - forge-mutante: Nada foi executado.` e o executor `'x. Nada foi executado.'` dão `None`; a recusa real da vez dá a causa esperada. A mudança no `bin/forge-testes` só acrescenta um teste ao mapa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta, a sonda S1 refeita e o teste do item; sem dependência nem segredo novos no delta.
