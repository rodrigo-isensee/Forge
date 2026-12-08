---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-agentes-tempo-outra-sessao
commit: 50131605bb499d2f8bdb22cc0de868ee4e6d2c2d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.916, PR 1310, cartão AGENTES-STATUS-TEMPO-SEM-QUEDA)

Veredito no head 50131605: aprovado, sem achado.

## Gatilhos
Gatilhos: hook de controle (hooks/agentes.py, teto de agentes R-TETO e lista `interrompidos`)

## Achados

## Sondas

## Detalhe dos achados
Delta lido: `git diff origin/develop...50131605` (hooks/agentes.py +8 -3, tests/test_agentes_refila_por_tempo.py, tests/mutantes/v049-agentes-tempo-outra-sessao.json, fragmento de changelog).

- Guarda nova em hooks/agentes.py:792: só o registro cuja `sessao` é igual ao `session_id` do hook (texto não vazio) pode virar `interrompido` com motivo `tempo`; ausente, vazia, número ou None contam como outra sessão e o session_id do hook ausente ou não texto não deixa nada virar `tempo`. A comparação de igualdade com `str` não lança; o `try` por registro segue isolando cada um.
- Lançamento liberado ou recusado a mais: nenhum. O teto conta a lista de `vigentes` (hooks/agentes.py:493), que não mudou e já tira o vencido de qualquer sessão por `dentro_do_prazo`; `caidos_por_tempo` só alimenta `interrompidos` (hooks/agentes.py:1724-1726), que não entra no teto nem em recusa: só é fechada por relançamento ou retomada (hooks/agentes.py:826-834). A mudança só encolhe `interrompidos`.
- Vaga do teto além do prazo: não há. O vencido alheio sai do estado (ataque 1: `agentes` e `interrompidos` vazios); o alheio dentro do prazo segue vigente e contando (ataque 6). Teto de idade para o registro alheio não é necessário: o prazo de `vigentes` já é esse teto.
- Ataques 1 a 7 da seção D1 do lote: cobertos pela classe `OutraSessao` de tests/test_agentes_refila_por_tempo.py, um teste por ataque; reproduzi o módulo (15 testes, OK) e o ataque 1 contra o hooks/agentes.py da develop (falha, como deve) e do head (passa). Os dois mutantes de tests/mutantes/v049-agentes-tempo-outra-sessao.json barram a remoção da igualdade e a da exigência de session_id em texto.
- Efeito colateral aceito pelo desenho do cartão, sem caminho de ataque: um agente da própria sessão anterior (sessão retomada com outro id) que passe do prazo deixa de ser refilado automaticamente; é disponibilidade do fluxo, não segurança, e o `caidos_da_sessao` segue cobrindo a sessão morta dentro do prazo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e testes locais do módulo tocado (FORGE_SUITE_PROCS=1); a suíte inteira veio do CI do PR no head 50131605, toda verde exceto o check que espera este parecer.
