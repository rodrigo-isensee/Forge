---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pq-variavel-toda-cerca
commit: a0df797bc7bd3ee9870398a14eebf474bfa275bf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049, guarda de variável em toda cerca (PR 1462, E1.2028), volta

Volta por delta. `forge-check parecer delta` sobre o parecer de bf6f2188 (commit caab386f): intervalo bf6f2188..689bc154, fora do domínio só `tests/test_pq_sem_variavel_skills.py`, "delta: nenhum arquivo do domínio mudou", "revalida: não". O parecer segue valendo e só passa ao código do head a0df797b; 61686514 e 689bc154 somam só os pareceres de review e QA. A rodada anterior fica no git (caab386f).

- ci: a0df797bc7bd3ee9870398a14eebf474bfa275bf verde

## Achados
- A1 (recomendado) tests/test_pq_sem_variavel_skills.py:37 · corrigido em a0df797b: o fechamento exige a mesma marca, sem texto, de tamanho igual ou maior; abertura com texto, recuo, 4 crases e til têm teste (`test_e_...`, :149).
- A2 (recomendado) tests/test_pq_sem_variavel_skills.py:34 · corrigido em a0df797b: "``` bash", zsh, til, caixa e recuo são lidos (`test_f_...`, :158); o limite restante (`{.bash}`, citação, recuo de 4 ou mais) está declarado no docstring de `_cercas`.

## Gatilhos
Gatilhos: nenhum (o delta só muda um teste de consistência entre a skill e o hook `conformidade`, que segue intocado e é quem barra na hora).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`; leitura do diff caab386f..a0df797b para o estado de A1 e A2. A suíte inteira vale pelo CI verde de a0df797b.
