---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pq-sem-variavel-skills
commit: f2f9474b5a327441d154ba6b7f3b51561930a774
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 pq-sem-variavel-skills (E1.1851), PR 1445

- ci: f2f9474b5a327441d154ba6b7f3b51561930a774 verde

Contagem por severidade: 0 crítico, 0 alto, 0 médio, 0 baixo. Depois do head só entrou o commit de parecer do review (`aee7bb4e`, um arquivo em `docs/reviews/`); nenhum código novo.

## Achados
- A1 (recomendado) tests/test_pq_sem_variavel_skills.py:1 · vermelho na base não demonstrável por forge-testes --vermelho: sem código de produção mudado (texto da skill já conforme), os 3 testes passam na base; a prova de que mordem são os 3 mutantes da spec, mortos.

## Critério → teste → resultado
| Critério (E1.1821) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma linha de comando de `skills/esperar-estado/` é recusada pelo hook `conformidade` (clone do Forge e projeto) | `test_a_nenhuma_linha_de_comando_da_skill_e_recusada_pelo_hook` | mínimo de 6 linhas lidas por `glob` (pasta vazia derruba) | passou |
| Arquivo novo com `$TMPDIR` ao lado do envio reprova, e só ele | `test_b_arquivo_novo_com_tmpdir_ao_lado_do_envio_reprova` | forma recusada no meio da frase | passou |
| A forma boa (log literal, `rc` entre aspas) segue liberada | `test_c_forma_literal_com_rc_entre_aspas_segue_liberada` | forma lida da SKILL.md, sem cópia | passou |

## Execução
- Local, `FORGE_SUITE_PROCS=1`: `python3 -m unittest tests.test_pq_sem_variavel_skills`: 3 testes, OK. Janela de carga: `cpu.pressure` ausente; `cpu.stat` do cgroup (`throttled_usec` 27265340521 acumulado no fim); a rodada dos mutantes esperou a máquina baixar do teto (1ª tentativa recusada por carga 1,00; depois load1/nproc 0,00).
- Vermelho: `bin/forge-testes --vermelho 506a8c88 --modulos test_pq_sem_variavel_skills` saiu 1: `vermelho: base=506a8c884987 head=f2f9474b5a32`; os 3 testes `H=ok · B=ok · não prova (passa na base)`; "nenhum teste prova a mudança". Esperado: não há correção de produção, o item é guarda sobre texto já conforme (A1).
- Mutantes: `bin/forge-mutante tests/mutantes/v049-pq-sem-variavel-skills.json`: 3 de 3 morreram: `skills/esperar-estado/envio-longo.md:7`, `skills/esperar-estado/envio-longo.md:23` e `skills/esperar-estado/SKILL.md:41`. Sobreviventes: 0.
- Cobertura de guarda: `bin/forge-mutante --cobertura --base 506a8c88`: nenhuma condição Python mudada sem mutante (o diff de `bin/forge-testes` é só mapeamento de módulos).
- CI do head f2f9474b: check-runs do commit todos success ou skipped, incluindo `bateria`, `catraca` e as 10 partes da suíte.
- PA-7: nenhuma classe de `achados-recorrentes.md` repetida.

## Parecer
Aprovado no head f2f9474b: 0 bloqueante, 1 recomendado (A1, vira cartão).
