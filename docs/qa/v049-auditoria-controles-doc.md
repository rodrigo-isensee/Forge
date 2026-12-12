---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-controles-doc
commit: b78342772f1e5d7ec4ddda10b519016488b75582
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: auditoria dos controles e conferência (PR 1413, E1.1615, classe T)

- ci: b78342772f1e5d7ec4ddda10b519016488b75582 verde
Lido com `gh pr checks 1413` no head (`gh pr view 1413 --json headRefOid` deu b7834277): tudo verde, fora `bateria (espera parecer)`, pendente por desenho até os pareceres; `bateria (pareceres)`, `catraca` e `catraca (conferência)` também passam.

Diff contra a develop (`git diff --name-only origin/develop...HEAD`): só `changelog.d/v049-auditoria-controles-doc.md` e os dois documentos em `docs/avaliacoes/` (82 e 84 linhas). `git diff --stat origin/develop...HEAD -- hooks bin tests .githooks` vazio: nenhum controle nem teste sai ou muda.

Comandos: `python3 -m unittest tests.test_forge.Neutralidade` na cópia do head: 3 testes, OK. `forge-check docs --base develop`: `docs: ok`, rc=0.

## Amostra de afirmações verificáveis
Auditoria (`auditoria-controles-2611.md`):
1. 82 linhas: `wc -l` = 82, confere.
2. `ESPERA_S = 240`: `grep -n 'ESPERA_S = ' hooks/pesado.py` = 240 na linha 68; a citação `hooks/pesado.py:54` não confere (A1).
3. Hooks citados (`quadro`, `meta`, `vigia`, `doutor`, `ambiente`, `_maquina`, `ordens`, `decisao`, `salvar`, `agentes`, `pesado`): `ls hooks` mostra todos, e `hooks/hooks.json` tem os eventos citados. Confere.
4. `comandos_por_papel.aq` e `so_leitura`: `python3 -c` sobre `hooks/conformidade.json` mostra `so_leitura.comandos_por_papel` com a chave `aq`. Confere.
5. "15 linhas" de `docs/engineering/achados-recorrentes.md` e AR-7, 8, 10, 11 em `hooks/parecer.py`, AR-13, 15 em `hooks/conformidade.py`, AR-14 em `tests/catraca.py`: `grep -n 'AR-'` mostra AR-1 a AR-15 e as últimas ocorrências citadas. Confere.
6. 37 de 360 merges com `[afrouxa-regra]`: `git log origin/develop --first-parent --since=2026-11-13T00:00Z --until=2026-11-26T23:59Z` dá 359 e 36; diferença de 1 pela borda da janela e do corte `707fea56`. Aceito como ordem de grandeza.
7. `docs/kanban/escapes.md` ausente neste checkout: `ls` confirma, o que a conferência também diz.

Conferência (`auditoria-controles-2611-conferencia.md`):
1. 84 linhas: `wc -l` = 84, confere.
2. Soma de AR "13 ocorrências" (AR-7 3, AR-8 3, AR-10 2, AR-11 5) e "12" (AR-13 2, AR-14 6, AR-15 4): `grep -n 'AR-'` em `achados-recorrentes.md`, confere.
3. R-CONTRIB "na dúvida sobre o alvo, falha fechado": `docs/regras/R-LIMITES.md:56`, confere (a mesma linha diz que o hook decide pela raiz da sessão, o que responde à dúvida do item 5).
4. Métrica `LAC-L2` e precisão de 50%: `docs/melhoria-continua.md:44`, confere.
5. #914, #916, #919, #878, #923, #927 como entregues: os commits de `git log origin/develop --first-parent` com esses números existem (b31f01fd, 346a7860, 7ceb445f, 3c833f3f, 22ceb2c8 e vizinhos). Confere. Os F1 a F6 vêm do estudo de atrito fora do repositório e não foram conferidos.

O item não tira nem muda controle ou teste (diff vazio em `hooks`, `bin`, `tests`, `.githooks`). Vermelho antes do verde e mutação: n/a, só documento, sem teste novo nem regra de código.

## Tabela critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief 857: dois documentos e o fragmento, sem mudar controle | `git diff --name-only` e `--stat` nos diretórios de código | diff sem código | passa |
| Neutralidade (R-NEUTRO) | `tests.test_forge.Neutralidade` | n/a | passa (3 testes) |
| Documentação conforme | `forge-check docs --base develop` | n/a | passa (rc=0) |
| Afirmações verificáveis | amostra de 5 por documento, acima | n/a | 1 divergência (A1) |

## Achados
- A1 (recomendado) docs/avaliacoes/auditoria-controles-2611.md:31 · cita `hooks/pesado.py:54` para `ESPERA_S = 240`, mas a constante está em `hooks/pesado.py:68` no head (o valor 240 confere).
