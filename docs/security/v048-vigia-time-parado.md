---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: 70eb121b0dd5684ab387044f7c999f360a5dcbf2
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR #1024, HOOK-TIME-PARADO-DESATUALIZADO, volta 1)

E14.552. Revisor, não autor. Delta lido por `forge-check parecer delta` (`ce20bff60..70eb121b0`): no domínio só `hooks/vigia.py`; fora dele, `tests/test_hook_vigia.py`, os dois JSON de mutantes e o changelog (lidos para conferir S1 a S4). 50c962b e 70eb121 se anulam (sem efeito líquido, conferido no diff).

- ci: 70eb121b0dd5684ab387044f7c999f360a5dcbf2 verde

Gatilhos: hook protegido (hooks/vigia.py), controle que analisa entrada livre (o texto do quadro cala parte do aviso).

## Resumo
Os dois bloqueantes da 1ª rodada estão resolvidos: A1 corrigido (a marca dispensa só o último `#n` antes dela, `entregue pelo`/`resolvido pelo` só o logo depois; hooks/vigia.py:714 e 732; testes em tests/test_hook_vigia.py:112 e 127); A2 corrigido (fronteira de palavra e `não` imediatamente antes, hooks/vigia.py:709; testes :117 e :122). S1 a S4 dão agora {988}, {1011}, vazio, vazio. O hook segue sem rede e sem processo; nenhum texto do quadro chega ao `reason`; o quadro é lido uma vez por Stop (hooks/vigia.py:782). O quadro ilegível com agente rodando calar o aviso inteiro é o comportamento declarado no brief (dúvida não bloqueia): aceito.

O que reprova: a nova varredura é quadrática no tamanho do trecho. Para cada marca, `_NUMERO_DO_PR.findall(trecho, 0, marca.start())` relê o trecho desde o início; um trecho longo, sem `|`, `;` nem `·`, com muitas marcas, estoura o timeout de 10 s do hook (hooks/hooks.json) muito abaixo do LIMITE_QUADRO de 4 MiB, que a 1ª rodada tinha conferido em 0,13 s. O orçamento de tempo é dimensão da matriz do analisador e regrediu neste delta.

## Achados
- A3 (bloqueante) hooks/vigia.py:732 · varredura quadrática: cada marca relê o trecho desde o início (findall de 0 a marca.start()); uma linha de 400 KB com "#1 espera " repetido leva 70 s e uma de 100 KB, 4,3 s, contra o timeout de 10 s do Stop; o vigia morre por tempo e o aviso some
- A4 (recomendado) hooks/vigia.py:709 · a negação só vale com "não " colado à marca: "#1011 não foi mesclado", "#1011 nunca mesclado" e "#1011 não-mesclado" ainda dispensam o PR; aceitar até duas palavras entre não/nunca e a marca, e o hífen como separador

## Sondas
- S5 · prs_dispensados("| " + "#1 espera " * 40000 + "|") (400 KB, uma linha) · espera: menos de 1 s (a 1ª rodada mediu 4 MiB em 0,13 s) · obtido: 70,48 s
- S6 · prs_dispensados("| " + "#1 espera " * 10000 + "|") (100 KB, uma linha) · espera: menos de 1 s · obtido: 4,33 s

## Detalhe dos achados
**A1, A2 (1ª rodada):** corrigidos, evidência no resumo.

**A3.** Evidência: hooks/vigia.py:731-732. Caminho: quem escreve o quadro (Jarvis, agente que move cartão, ou texto colado de fora numa célula) grava uma linha longa sem separador com muitas marcas; em todo Stop do Jarvis o vigia passa do timeout de 10 s e é morto: o aviso de time parado e o de agente preso somem, e cada turno atrasa 10 s. Severidade: média (supressão do alarme, sem dado nem segredo). Correção mínima: uma passada linear por trecho, com uma expressão que case `#(\d{1,7})\b` ou a marca e guarde o último número visto; ao casar a marca, dispensar esse número. Somar S5 ao teste como caso de abuso com orçamento (por exemplo, 4 MiB numa linha em menos de 1 s) e mutante. Esforço: P. Dono: forge:tech-lead.

**A4.** Evidência: hooks/vigia.py:709 e 714 (lookbehind fixo `(?<!\bnão )`). Caminho: o quadro anota a negação numa forma comum e o vigia cala o PR não mesclado. Fica `recomendado`: a correção mínima de A2 pedia `não`/`ainda não` antes da marca, e isso foi cumprido. Esforço: P. Dono: forge:tech-lead.

Dimensões conferidas nesta volta: posição do número (antes, depois, dois antes, nenhum), negação (colada, com palavra no meio, com hífen, com espaço duro, com til combinante), palavra que contém a marca, separadores, colunas encerradas (`Pronto`, `Fechado sem entrega`; `entregue pelo` segue valendo nelas, como aceito na 1ª rodada), título de coluna diferente do modelo (`templates/projeto/KANBAN.md`), quadro ausente e ilegível, tamanho e tempo. Reprovada só a de tempo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff, sondas locais na função (biblioteca padrão, `python3 -I`), `tests.test_hook_vigia` local (10 testes, OK); CI do Revisar-sha conferido por `gh run list --commit` (CI, Catraca e Obsoletas com sucesso). Sem varredura de segredos: o delta não toca configuração nem credencial.
