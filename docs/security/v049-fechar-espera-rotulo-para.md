---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-espera-rotulo-para
commit: 284961505d2316a67eed420ee7c49b02d69ee057
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.678, PR 1273, FECHAR-ESPERA-ROTULO-PARA)

Escopo: diff `b190a739..28496150` (bin/forge-fechar +22, doc, fragmento, testes e mutantes). Controle do Forge: o fechamento que mescla na `develop` e a promoção (P6).

## Gatilhos
Gatilhos: controle do Forge (bin/forge-fechar, portão de merge pela conta do dono), catraca e rótulo afrouxa-regra.

## Achados

## Sondas

## Detalhe dos achados
Ataque avaliado: o código 6 ou a leitura dos check-runs (`catraca_parada_nos_runs`) deixarem mesclar sem rótulo ou sem catraca verde, ou um nome de check forjado (job de workflow de PR com o nome `catraca (conferência verde, falta rótulo)`) destravar a espera. Resultado: não explorável.

- As duas chamadas novas (bin/forge-fechar:2486 no passo 4, bin/forge-fechar:1252 em `checks_do_head_verdes`, passos 6 e P6) só levam a `esperando_rotulo` (bin/forge-fechar:661-665), que termina com `exit 6` antes de qualquer merge. Nenhum caminho novo chega a `mesclar_direto`; o portão de merge (todo check-run do head em `completed/success`, FECHAR-NUNCA-AUTO) segue intacto e é reavaliado do zero na retomada.
- Nome forjado: o efeito máximo é parar com 6 (negação de serviço no próprio PR do atacante, que já controla o PR). Não remove a exigência de `catraca` verde: em `checks_do_head_verdes` a condição exige `catraca` ausente; com ela vermelha, o laço já morre antes (bin/forge-fechar:1238-1240).
- Chamadores tratam 6 como falha: `--lote` (bin/forge-fechar:1682, só 0 e 3 seguem), `--laco` (bin/forge-fechar:1763-1767, cai no ramo de parada), `--corte` (bin/forge-fechar:2031, repassa e sai). O `trap fim` (bin/forge-fechar:573-588) preserva o rc e solta a trava por PR.
- Sondas de abuso executadas (nenhuma prova bloqueante, por isso fora do bloco `## Sondas`), com o ambiente falso dos testes: S1 nome forjado + `catraca` em fail no passo 4 com `--esperar-rotulo`: rc 6, sem merge; S2 nome forjado com o rótulo já no PR e sem `catraca`: rc 1, sem merge; S3 P6 com nome forjado + `catraca` completed/failure: rc 1, sem merge; S4 P6 com nome forjado + `catraca` in_progress: rc 1, sem merge.

Observação sem caminho de ataque (fora de segurança, para o tech-lead se quiser): `catraca_parada_nos_runs` não olha o rótulo; no P6, com o rótulo aplicado e a execução do evento dele ainda não criada, a parada diz "esperando rótulo" por engano. Falha fechada (para, não mescla) e a retomada resolve.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `tests.test_fechar_espera_rotulo_para` e `tests.test_fechar_rotulo_perdido` (19 testes, OK), sondas S1-S4 locais; CI do head 28496150 verde (suíte 10/10, instalação, catraca), salvo `bateria (espera parecer)`, que aguarda este parecer. Lacuna: gitleaks, Semgrep e zizmor ausentes no PATH (sem impacto: o diff não toca segredo nem workflow).
