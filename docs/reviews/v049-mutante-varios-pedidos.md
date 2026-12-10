---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-varios-pedidos
commit: a314af89ddccc0363c2180478d913eea5d2931ef
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (MUTANTE-ENTREGA-DE-VARIOS-PEDIDOS-E-LOG-SHA40; E1.1206 e revalidação E1.1216, PR 1366)

- ci: a314af89ddccc0363c2180478d913eea5d2931ef verde

## Escopo lido
Diff `9e5c478d..b2c24cd9` (2 commits): `bin/forge-mutante` (`validar_specs`, `rodadas` nova, `main` e a docstring do módulo), `tests/test_forge_mutante.py`, `tests/mutantes/v049-mutante-varios-pedidos.json` (nova), `tests/mutantes/lote-mutante.json` e `tests/mutantes/v047-mutante-diagnostico-2.json` (realinhadas), e o fragmento `changelog.d/v049-mutante-varios-pedidos.md`. Classe C (controle do Forge). Código: 34 linhas em `bin/forge-mutante`, um comportamento, dentro do teto (H1).

## Verificações
- **Id repetido no mesmo pedido segue recusado.** `validar_specs` agrupa os ids por pedido (a dividida `<pedido>-<n>.json` cai no mesmo grupo pelo `pedido_da_spec`) e recusa a repetição dentro do grupo. O teste cobre os dois lados: o mesmo id em `x` e `x` recusa, em `x` e `y` passa; a dividida `x-2` com o mesmo id de `x` recusa. Cada rodada tem a sua pasta (`mkdtemp` por `principal`), por isso o id igual em pedidos diferentes não colide nas cópias. Mutantes na guarda `bin/forge-mutante:521`: `repetidos = []` (`lote-mutante.json`) e `count > 2` (`v049-mutante-varios-pedidos.json`), mortos no log do autor.
- **Spec inválida segue barrando tudo.** `validar_specs` roda sobre a lista inteira em `main`, antes de `escolher`, `dirigir` e `rodadas`; uma spec ruim de qualquer pedido sai 2 sem rodar nenhum mutante (`test_segunda_spec_invalida_barra_tudo_antes_de_rodar` e os mutantes de validação da `lote-mutante.json`, `bin/forge-mutante:493` a `:516`, seguem iguais e mortos).
- **rc combinado.** `rodadas` devolve o `max` dos `principal` (2 > 1 > 0). O teste novo dá `x` morto e `y` sobrevivente e exige rc 1 no processo e `rc=1` na última linha do log; trocar o `max` por `min` daria 0 e o teste cai. O gerador nunca fica vazio: `escolher` recusa id ausente e `dirigir` recusa quando nenhum mutante cai no diff, então ao menos um grupo tem mutante. `escolher` e `dirigir` mantêm o número e a ordem das specs, e o `zip(args.spec, specs)` de `rodadas` não desalinha.
- **Mutantes retirados das specs antigas.** O de `lote-mutante.json` (`if False:`) e o de `v047-mutante-diagnostico-2.json` (`> 2`) ancoravam em `if len(por_pedido) > 1:`, linha que o cartão apaga. A spec nova declara a isenta desse trecho, e `forge-mutante --cobertura --base 9e5c478d` imprime `isenta · bin/forge-mutante:520(base)` e `coberta · bin/forge-mutante:1450` (o filtro do pedido sem mutante, na spec nova); nenhuma guarda mudada fica sem mutante. O mutante de `v047-mutante-diagnostico-2.json` na âncora `zip(nomes or [...]`, que continua existindo, passa a provar o reconhecimento da dividida pelo nome (`bin/forge-mutante:519`, morto no log). `forge-mutante --conferir --base 9e5c478d`: `conferidas: o trecho de cada spec do diff está no lugar` (AR-12 evitado no próprio PR).
- **Log único.** `com_log` escreve `head=` e `branch=` uma vez e o `rc=` uma vez, em volta de `rodadas`; o `forge-check entrega --mutantes` lê várias linhas `forge-mutante: pedido=` (`LINHA_DO_MUTANTE`, `bin/forge-check:4295`). O log do autor (`/tmp/claude-0/forge-mutantes-melhoria-v049-mutante-varios-pedidos.log`) já tem essa forma: `head=b2c24cd9...`, três rodadas (v049-mutante-varios-pedidos, lote-mutante, v047-mutante-diagnostico), 16 mutantes mortos, `rc=0`; os `spec=` batem com o `sha256sum` das três specs no head.
- **Mutação no review.** Rodei só os testes do item: os 16 de `ValidacaoDaSpec` passam; os 2 de `Execucao` novos saem 2 aqui porque o `forge-mutante` recusou pela carga ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"). Não rodei à mão; vale o log do autor acima e o CI verde no head.
- **Afrouxa regra?** Sim, e está destacado no PR: a recusa de pedidos diferentes sai e dois testes são renomeados (a catraca acusa; `catraca (espera rótulo)` aguarda o rótulo do dono). O que seguia valendo da recusa (id repetido no mesmo pedido, conjunto vazio, spec inválida) segue provado por teste e mutante. O PR traz medida e critério de reversão.
- **CI:** run 48352768092 no head b2c24cd9 (conferido pelo `gh run view --json headSha`), todos os checks concluídos verdes, fora `bateria (espera parecer)` e `catraca (espera rótulo)`.
- **Commits:** dois, Conventional Commits em português; o `import shlex` que só servia à mensagem retirada sai junto.

## Revalidação (E1.1216, volta 1)
Delta lido: `forge-check parecer delta docs/reviews/v049-mutante-varios-pedidos.md`, intervalo `b2c24cd9..a314af89`, no domínio só `tests/test_forge_mutante.py` e `tests/mutantes/v049-mutante-varios-pedidos.json` (commit a314af89; os outros três commits do intervalo são pareceres). O código de `bin/forge-mutante` não mudou.
- **Teste novo** `test_sobrevivente_no_primeiro_pedido_da_rc_1_mesmo_com_o_ultimo_limpo`: o pedido `y` (sobrevivente) roda antes de `x` (morto); exige rc 1, a ordem `y`, `x` e `rc=1` no fim do log. Fecha o buraco do teste anterior, em que o sobrevivente vinha por último e o rc da última rodada passaria.
- **M3** (`max` trocado pelo rc da última rodada, `bin/forge-mutante:1450`): com o teste novo, a última rodada é `x`, de rc 0; o mutante sai 0 e o teste cai. A âncora `de` existe no head.
- **M4** (agrupar por arquivo, `bin/forge-mutante:1449`): o teste citado usa `x-1.json` e `x-2.json` do mesmo pedido; por arquivo seriam três rodadas e a asserção de duas linhas `pedido=` cai. A âncora `de` existe no head.
- **Log do autor** `/tmp/claude-0/forge-mutantes-v049-melhoria-v049-mutante-varios-pedidos-tech-lead.log`: `head=a314af89...`, M1 a M4 da spec v049 mortos, os das outras duas specs mortos, `rc=0`; os `spec=` batem com o `sha256sum` das três specs no head.
- Rodei os 2 testes do item: saem 2 aqui pelo semáforo da máquina ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"), falha de ambiente, não do teste; valem o log do autor e o CI.
- **CI:** run 48369718695 no head a314af89 (`gh run view --json headSha`: a314af89, success), todos os checks concluídos verdes, fora `bateria (espera parecer)`, `catraca (espera rótulo)` e `catraca`, que esperam o parecer e o rótulo `afrouxa-regra` do dono.
- O A1 anterior segue como estava (recomendado).

## Achados
- A1 (recomendado) bin/forge-mutante:1450 · `rodadas` roda todas as rodadas mesmo depois de uma sair 2 (árvore mudou, erro de cópia); a rodada seguinte gasta tempo e o rc já é 2. Parar no primeiro 2 deixa o log mais curto e honra o "recomeça do zero".

## Parecer
Aprovado. A mudança troca a recusa de pedidos diferentes por uma rodada por pedido com rc combinado e log único, sem enfraquecer o que a recusa protegia: id repetido no mesmo pedido, spec inválida e o rc pior seguem provados por teste e mutante, e os mutantes retirados das duas specs antigas tinham por alvo só a linha apagada, agora isenta. Na volta 1, o delta (um teste e os mutantes M3 e M4) fecha os A1 da segurança e do QA sem tocar o código; segue aprovado. A1 é recomendado e vira cartão depois do merge. O merge ainda depende do rótulo `afrouxa-regra` do dono.
