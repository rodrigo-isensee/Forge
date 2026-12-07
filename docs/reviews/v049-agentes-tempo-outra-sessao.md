---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-agentes-tempo-outra-sessao
commit: 50131605bb499d2f8bdb22cc0de868ee4e6d2c2d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.914, PR 1310, cartão D1)

## Escopo lido
- Diff `ac3cf44d..50131605`: `hooks/agentes.py` (+8 -3), `tests/test_agentes_refila_por_tempo.py`, `tests/mutantes/v049-agentes-tempo-outra-sessao.json`, fragmento em `changelog.d/`. Dentro do teto H1, um comportamento só.
- O commit posterior `e64c22c2` só traz `docs/security/`; não muda o código revisado.

## Verificação
- ci: 50131605bb499d2f8bdb22cc0de868ee4e6d2c2d verde
- suíte: 50131605bb499d2f8bdb22cc0de868ee4e6d2c2d rc=0 módulos=test_agentes_refila_por_tempo
- Runs no sha revisado: CI 47937178223 e Catraca 47937178340, todos os jobs `success` (ou `skipped`, os de push na develop).
- Teste afetado, um processo: `python3 -m unittest tests.test_agentes_refila_por_tempo` · 15 testes, OK.
- Mutantes declarados (`bin/forge-mutante tests/mutantes/v049-agentes-tempo-outra-sessao.json --processos 1`): os dois morreram na guarda `hooks/agentes.py:792` (a que exige `session_id` texto não vazio e `sessao` igual).
- Cobertura de guardas do diff (`bin/forge-mutante --cobertura --base ac3cf44d`): `hooks/agentes.py:792` coberta pelos dois mutantes da spec; única linha de guarda mudada.

## Leitura (hook de controle)
- Nada é liberado ou recusado a mais: a guarda só filtra `caidos_por_tempo`, que alimenta `interrompidos`; a lista `agentes` (o que conta no teto R-TETO e decide `lancar`) segue vindo de `vigentes`, sem mudança.
- O registro alheio não segura vaga além do prazo: `vigentes` já o tira ao vencer (teste do ataque 1 confere `agentes == []`); dentro do prazo segue contando (ataque 6). Teto de idade próprio para o alheio não é necessário.
- A guarda espelha o critério que `Liberacao.status` já usava (`sessao` igual ao `session_id` do hook), então "sem prova de parada" deixa de ser lido como queda só onde a prova nem era procurada.
- Os 7 ataques da seção D1 têm teste de comportamento (sem leitura de fonte); `session_id` ausente no hook não quebra o evento (ataque 5, pelo `atualizar_estado`).
- Commit em Conventional Commits, mensagem clara; fragmento de changelog presente.

## Parecer
Aprovado no head 50131605. A correção é mínima, fecha a queda por tempo sem prova para o agente de outra sessão, mantém a regra da mesma sessão e não altera a contagem do teto nem a decisão de lançamento.
