---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: 047a762391abd5f951dc6ee4b234731558ff8814
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049-merge-esperar-pareceres (E1.1931, PR 1446), revalidação do delta 21eede3b..047a7623

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0. Veredito: aprovado. A correção da volta E1.1927 (A3 da segurança: `melhoria/_modelo` e `melhoria/README` não abrem o modelo nem o README da pasta como parecer) está provada: teste novo vermelho sem ela e os mutantes E37 e E38 mortos.

`gh pr view 1446 --json headRefOid`: o head é `047a762391abd5f951dc6ee4b234731558ff8814`, o mesmo do brief; depois dele só o commit de parecer da segurança (`39195e05`, só `docs/security/…md`). Nenhum código novo.

## Delta lido (`git diff 21eede3b 047a7623`)
- `bin/forge-fechar` (`avancar_so_de_parecer`): `nome_ref` só vale com `^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$` e diferente de `README`; senão cai no `$pedido`. Linha de guarda mudada: 1 (a condição), coberta por E37 (classe de caracteres aceita `_`) e E38 (README liberado); a guarda anterior (barra no nome, E36) segue coberta.
- `tests/test_fechar_esperar_pareceres.py`: teste novo com 4 subTests (`_modelo` em security e devops, `README` em reviews e qa); o `forge-check` falso passa a pular README e `_*` e a conferir `branch:` como o real.
- `tests/mutantes/v049-merge-esperar-pareceres-5.json`: E37 e E38.
- `tests/test_reval_delta.py`: 1 linha em `CITACOES_CONHECIDAS` (o README sintético do falso), sem efeito de regra.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3 da segurança: nome de branch que o forge-check pula (`_modelo`, `README`) não abre o modelo como parecer | test_a1_v_branch_com_nome_que_o_forge_check_pula_nao_abre_o_modelo (4 subTests) | nome começando por `_`, nome README, pastas security/devops/reviews/qa | passou; vermelho na base; mortos E37 e E38 |
| Branch com barra no nome não abre subpasta | test_a1_v_branch_com_barra_no_nome_nao_abre_subpasta | nome com `/` | passou (H=ok), guarda; morto por E36 |
| Demais A1 a A5 | os outros 20 testes do módulo | iguais aos pareceres anteriores | passaram (H=ok em todos) |

## Vermelho antes do verde
`PYTHONDONTWRITEBYTECODE=1 bin/forge-testes --vermelho 21eede3b --modulos test_fechar_esperar_pareceres`:
`vermelho: base=21eede3b0f75 head=047a762391ab módulos=test_fechar_esperar_pareceres (restrito por --modulos)`
`revertidos à base: bin/forge-fechar` · `mantidos no HEAD: tests/mutantes/v049-merge-esperar-pareceres-5.json, tests/test_fechar_esperar_pareceres.py, tests/test_reval_delta.py`
`tests.test_fechar_esperar_pareceres.EsperarPareceres.test_a1_v_branch_com_nome_que_o_forge_check_pula_nao_abre_o_modelo · H=ok · B=falha · prova (asserção)`
`contagem: não prova (passa na base)=20; prova (asserção)=1`. Os 20 que passam na base já existiam e não dependem da correção; o teste novo é o que prova.

## Mutação
`PYTHONDONTWRITEBYTECODE=1 bin/forge-mutante tests/mutantes/v049-merge-esperar-pareceres-5.json --base 21eede3b` (saída 0; semáforo indisponível no sandbox, a máquina tinha folga: load1/nproc 0.00, 10.9 GB livres):
`base=21eede3b0f75d64bdd81b2c4decba2b750464aea mb=21eede3b0f75d64bdd81b2c4decba2b750464aea rev=047a762391abd5f951dc6ee4b234731558ff8814`
E32 morreu (bin/forge-fechar:2402) · E33 morreu (2402) · E34 morreu (2402) · E35 morreu (2402) · E36 morreu (2390) · E37 morreu (2390) · E38 morreu (2390). Nenhum sobrevivente; nenhum equivalente declarado. E37 e E38 caem pelo teste novo.

## CI
`gh api …/commits/047a762391abd5f951dc6ee4b234731558ff8814/check-runs`: todos os check-runs concluídos em success ou skipped (nenhum pendente, nenhum falho), inclusive suítes 1 a 10 de 10, `bateria (passos)`, `bateria (verificações longas)`, `bateria (pareceres)`, `teto de pulados`, `catraca` e `catraca (conferência)`. Sem linha de suíte local (decisão do dono 13/12 15:56).
- ci: 047a762391abd5f951dc6ee4b234731558ff8814 verde

Sem E2E de navegador nem acessibilidade: mudança de linha de comando. Sem janela de carga (não é rodada de velocidade).

## Achados
- A1 (recomendado) tests/test_fechar_esperar_pareceres.py:110 · herdado: A5 (`--admin`) guarda regressão, não prova vermelho; vira cartão depois do merge, não bloqueia.
