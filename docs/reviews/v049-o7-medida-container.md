---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-o7-medida-container
commit: 5a4bdb8b261f717d4a28f25ccef991965aeef9b3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, O7: o semáforo e o hook pesado medem o container pelo cgroup v2 (PR #1195, E1.283)

Segunda rodada, só o delta. O delta foi lido por `forge-check parecer delta docs/reviews/v049-o7-medida-container.md`, no intervalo `68ba8c41..5a4bdb8b`. No domínio do review entram `hooks/agentes.py`, `tests/test_agentes_medida_cgroup.py` e as três specs `tests/mutantes/v049-o7-medida-container{,-2,-3}.json`. A primeira rodada, reprovada no `68ba8c417f14035191dbc13be9c8652e2667eec7`, está no histórico deste arquivo.

- ci: 5a4bdb8b261f717d4a28f25ccef991965aeef9b3 verde

Fonte: `gh pr checks 1195`, run 47416353466, com `headSha` 5a4bdb8b e `conclusion` success. Passaram as 10 partes da suíte, `instalação (python 3.14)` (e2e), `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (passos)`, `teto de pulados` e `catraca (conferência)`. Só `bateria (espera parecer)` aguardava, e é ela que espera este parecer. Depois do run, o único commit na branch é o parecer de segurança (b0c01c09), que mexe só em `docs/security/`.

## Delta conferido
1. **A1 (bloqueante): resolvido.** `cgroup()` agora grava bytes inteiros, com `int(limite_gb * GB)`.
   - `test_fronteira_da_folga_3_gb_livres_com_bytes_inteiros` (linha 65) confere que 3,1 GB livres admitem e 2,9 GB esperam. Também afirma que `medir()[1]` vale 3,1, o que prova a leitura pelo cgroup, sem cair no `/proc`.
   - `test_com_4_5_gb_livres_a_folga_e_3_e_nao_5` (linha 72) refaz a S1 e obtém `(0.0, 4.5, 8.0)` com livre True.
   - O teste antigo passou a afirmar a regra `max(piso, 3)`, que é a que vale.
2. **A2 (recomendado, entrou junto com o A1 do parecer de segurança): resolvido.**
   - `aperto_da_cpu` grava a leitura em `cpu-anterior.json`, na pasta da máquina. Um processo novo usa essa leitura como base se ela tiver menos de 60 s.
   - Sem base nenhuma, conta como estrangulado quando `nr_throttled/nr_periods` fica em 0,5 ou mais.
   - Sem `nr_throttled`, a carga vira None, sai um aviso de uma linha e a máquina recusa. Isso nunca vira carga 0.
   - A S2 foi refeita em `test_sem_base_a_razao_de_estrangulamento_pesa` (linha 109): carga 4,0 e livre False.
   - Neste container, `cpu.stat` marca 3848/20802, ou seja, 0,18. A razão não trava o uso normal.
3. **A3 (recomendado): resolvido.** As três specs têm 8, 7 e 8 mutantes, todos dentro do teto de 8. As guardas novas do delta estão declaradas, uma por linha.
4. **A4:** cortado por DECISÃO TÉCNICA de 04/12 17:01 e mandado a ideias. Não foi conferido.
5. **Segurança A2 (`FORGE_CGROUP`):** agora só aperta a memória, pelo `min` com o `MemAvailable` do nó, e entra na lista de escapes. Cito o parecer do `security-engineer` aprovado no 5a4bdb8b e não o refaço.
6. **Mutantes e testes**, só os afetados, um módulo por vez, pela ordem do dono de 04/12.
   - `bin/forge-mutante --processos 1` nas três specs: 23 de 23 morreram, com rc 0 em cada uma. O M5 da `-3` morreu por erro do teste sob o mutante.
   - `--conferir --base 68ba8c41`: os trechos estão no lugar.
   - `--cobertura --base 68ba8c41`: as 7 guardas do delta estão cobertas.
   - `tests.test_agentes_medida_cgroup` (18 testes) e `tests.test_pesado_livre`: OK.
7. **Tamanho:** 63 linhas a mais e 9 a menos em `hooks/` contra a base `7a1469ee`, dentro do teto de 150 (H1). É um comportamento só.

## Achados
- A5 (recomendado) tests/test_agentes_medida_cgroup.py:136 · O teste do escape FORGE_CGROUP lê o texto da fonte, e é o único que mata o M1 da spec -3. Sugestão: um teste de comportamento que chame lancar com FORGE_CGROUP no ambiente e confira o registrar_escape.

## Parecer
**Aprovado** no head `5a4bdb8b261f717d4a28f25ccef991965aeef9b3`.

- O A1, que bloqueava, foi corrigido e tem teste de fronteira no caminho do cgroup.
- O A2 e o A3 entraram nesta volta.
- O A5 é recomendado e vira cartão depois do merge, nas ideias.
