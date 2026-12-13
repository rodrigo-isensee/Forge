---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-reverte-1432
commit: ffc8a50407fa4a262ecf5afa85a83d4b9f1194e0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 reversão do PR 1432 (PR 1444, E1.1830)

- ci: ffc8a50407fa4a262ecf5afa85a83d4b9f1194e0 verde

Escopo: a reversão é exata e só sai o que o PR 1432 trouxe. Sem código novo; o head não tem commit depois de ffc8a504 além de parecer (`gh pr view 1444 --json headRefOid`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Reversão exata | `git diff --stat 4a108a57 HEAD` (4a108a57 = 1.º pai do merge 506a8c88): só changelog.d/v049-reverte-1432.md (+2) | arquivo a mais ou a menos no diff | passou |
| Testes e guardas que saem são só os do 1432 | `git diff 4a108a57 HEAD -- tests` = 0 linhas; `git diff --stat 4a108a57 506a8c88` lista exatamente os 10 arquivos do 1432 (catraca.py, test_catraca.py, test_catraca_autoria.py, 3 specs v049-e1819-4/5/6, changelog e 3 pareceres) | teste ou guarda alheio ao 1432 removido | passou |
| Mutação (cobertura) | log de cobertura do Controlador, base=506a8c88 rev=ffc8a504: 3 specs removidas e 8 linhas da catraca apagadas (2263, 2446, 2551, 2564, 2569, 2573, 2584, 2587), rc=1 esperado | guarda apagada sem ser do 1432 | passou: tudo era do 1432 |
| CI do head | `gh pr checks 1444`: runs 49140502781 e 49145701999 do head ffc8a504, suíte 3.12 partes 1 a 10, 3.14, instalação, pareceres, passos, verificações longas: pass | check pendente ou vermelho | passou |

## Suíte local
Não rerrodei a suíte (CI do head). Os dois módulos da catraca, rodados à mão, estouraram 280 s (rc=124) sem veredito; não valem como prova. O log de pronto do Controlador traz só python3.14 rc=0 dos afetados e python3.12 rc=ausente, sem a linha de módulos test_catraca e test_catraca_autoria; por isso este parecer não grava a linha de suíte (ela fica com quem tiver o log que a sustente). O CI do head cobre esses módulos em 3.12.

## Bugs
Nenhum.
