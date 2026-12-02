---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-volta-sha-dos-bytes
commit: 177ccf1fe4fb3a7aaf75d4dad654da4b7249f75a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (volta pelo sha dos bytes conferidos, E14.1292; review E14.1310)

Rodada 1, só o diff `268766ea...177ccf1f` (5 arquivos, 6 linhas de código em `bin/forge-check`; H1 dentro do teto).

- ci: 177ccf1fe4fb3a7aaf75d4dad654da4b7249f75a verde

## Parecer
Aprovado. `voltas_da_branch` passa a tirar o próprio brief da contagem só se o sha256 dos bytes que a conferência leu (`sha_proprio`) está nos selos do nome; a releitura do disco não basta, o que fecha a corrida entre as duas leituras (à mão conferido, selado no disco). Conferido: o `texto` dos três chamadores de `avaliar_brief` vem de `conteudo.decode("utf-8")` estrito, então `texto.encode("utf-8")` reproduz os bytes lidos; o outro chamador de `voltas_da_branch` (linha 5221) não passa `proprio`, sem regressão pelo `sha_proprio=None` padrão (falha fechada: sem sha, o próprio conta).

Testes: `ProprioPelosBytesConferidos` cobre o ramo da corrida (à mão conferido com o selado no disco conta a volta 3) e o controle (selado conferido sai). Guardas do diff com mutante declarado: M1 (`bin/forge-check:5166`) e M2 (5402) morrem; o M6 de `v048-volta-selada.json`, ajustado à nova assinatura, também morre. Commits limpos, fragmento de changelog presente.
