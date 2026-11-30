---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rele-pr
commit: 5c3b1078c7cf3376dd96547535717fc2118b3491
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 997, E14.261, 1ª rodada)

Escopo: diff `a25d07ab..5c3b1078` (bin/forge-fechar, tests/test_forge_fechar.py, tests/mutantes/v048-fechar-rele-pr.json, M3 de tests/mutantes/lote-unico-032-l02.json, fragmento do changelog).

## Gatilhos
Gatilhos: controle do Forge (passo de merge do forge-fechar), saída de ferramenta externa (gh) que decide o fluxo.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- Fluxo: `reler_apos_ready` (bin/forge-fechar:1078) só é chamada quando o `gh pr ready` falha com o PR em rascunho (bin/forge-fechar:2086). `mesclado_por` é zerado antes (bin/forge-fechar:2085), então não vem do ambiente. MERGED relido só pula o `mesclar_direto` (bin/forge-fechar:2089); `esperar_o_merged` e as conferências de MERGED, head igual ao conferido, base igual ao alvo e commit de merge presente (bin/forge-fechar:2097-2101) continuam valendo para esse caminho. Rascunho, CLOSED, estado vazio e leitura que falha param sem merge.
- Sondas que tiram a dúvida (a classe `ReleituraAposReady` com MERGED vindo da releitura): head final de outro commit, rc=1 "consta MERGED com o head ffff…, não o conferido"; base `main`, rc=1 "consta MERGED na base main, não em develop"; sem commit de merge, rc=1 "consta MERGED sem commit de merge". Em nenhuma houve `gh pr merge`.
- Saída relida no log: o login de `mergedBy` vai ao stdout sem filtro (bin/forge-fechar:1085). Uma sonda com caractere de escape no login falso passou ao terminal, mas o login do GitHub só aceita letras, dígitos e hífen (e o sufixo `[bot]`), e o estado só entra em comparação literal; sem caminho de ataque realista, não vira achado. Ele não decide nada além de pular o merge, que já é conferido depois.
- Testes: os 7 de `ReleituraAposReady` rodados localmente no Revisar-sha, OK. Mutante M3 realinhado à linha nova sem perder o alvo (o `if` do rascunho).

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: shellcheck em bin/forge-fechar, limpo. Lacuna: varredor de segredos ausente no PATH (diff sem credencial na leitura). CI do head 5c3b1078 no PR 997 verde nos jobs de suíte, bateria e catraca, conferido por `gh pr checks`.
