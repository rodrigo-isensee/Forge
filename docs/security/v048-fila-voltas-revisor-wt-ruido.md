---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fila-voltas-revisor-wt-ruido
commit: d0e9eb5060f78584373d73ae5cbba3d1e4de2f12
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (VOLTAS-REVISOR-WT-RUIDO, PR 1156)

Escopo: o diff do PR contra `origin/develop` (merge-base e5433f8f): `bin/forge-check:2230-2234` (cmd_pr), `bin/forge-testes` (lista FORGE_CHECK), o teste novo `tests/test_voltas_revisor_wt_ruido.py`, a spec `tests/mutantes/v048-fila-voltas-revisor-wt-ruido.json` e o fragmento do changelog. Os commits de FORGE-CHECK-GIT-EM-LOTE do intervalo desde o Base-sha já estão na develop e ficam fora.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check pr`, portão de pareceres, R-SEGURANCA)

## Detalhe dos achados
Sem achado. Pergunta do brief: juntar o aviso não deixa passar parecer ausente, de outra branch ou reprovado.

- O agrupamento só muda o texto: com `ilegiveis` não vazio, sai uma linha em `saida` (o 1.º sha, a contagem dos distintos), no lugar de uma por sha (`bin/forge-check:2230-2234`). Segue `saida.append`, não o `ausente()`, então o `--previo` não o rebaixa a aviso; a lista vazia não dá linha, como antes (o laço vazio também não dava).
- `ilegiveis` não é lido depois em `cmd_pr` (a reatribuição é local); os ramos de parecer ausente, sem parecer da branch, fora da branch, blob diferente, reprovado, autoria e `reprovados_escondidos_do_pr` (`bin/forge-check:2235-2302`) não mudaram. `ultimos_do_historico` e o filtro K-156 `de_outra_branch` (`bin/forge-check:2772-2806`) também não: o que é ilegível e o que é de outra branch é decidido como antes.
- Nenhum outro consumidor analisa o texto da linha por sha (grep em `bin/`, `hooks/`, `scripts/`, `.githooks/`); o `conferida_da_branch` (`bin/forge-check:2812-2814`) já dava uma linha só.
- Perda de informação: os demais shas não aparecem, mas a ação é a mesma (`git fetch`) e a contagem avisa que há mais; não abre caminho de ataque (quem forja um sha no Histórico continua reprovado).
- Teste: `test_varios_shas_ilegiveis_dao_uma_linha_com_a_contagem` confere a linha exata e rc != 0; os mutantes VR-M1 (desliga o bloco), VR-M2 e VR-M3 morrem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, grep, o teste novo rodado (2 testes, OK), `forge-mutante` da spec do item com a carga abaixo de 8 (3 de 3 morreram em d0e9eb5060f7), CI do head d0e9eb50 verde (suíte 10/10, instalação, catraca, bateria; só o check "bateria (espera parecer)" pendente, que espera este parecer). Suíte inteira não rodada localmente (ordem do dono: máquina carregada). Varredura de segredos e de workflow não se aplica (o diff não toca segredo nem workflow).
