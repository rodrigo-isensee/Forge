---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-briefs-lote1-parecer
commit: d8258f80fe2dcb13f2b08e5fac22c15e727288eb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (revalidação, E1.2541)

Delta lido por `forge-check parecer delta`: fragmento de changelog, `envio-de-parecer.md` item 7, `por-tema.md` item Parecer e `tests/test_forge_check_pr.py` (classe `ProvaDoParecerPorCaso`, 4 testes). Nada em `bin/` mudou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 (revalidação antes da conferência não faz o `--previo` falhar) | `test_aprovado_com_a_linha_ci_passa_e_a_conferencia_ausente_so_avisa` | conferência ausente vira aviso, rc=0 | texto novo diz `rc=0` com aviso; teste passa |
| A2 (sem `- ci: verde` a gravar, vale o estado lido) | texto do item 7 ("o relatório cita o estado lido (pendente ou sem PR)") | CI pendente, sem PR | texto presente; resolvido |
| Reprovado: única violação é a do veredito | `test_reprovado_a_unica_violacao_e_a_do_veredito` | veredito reprovado | passa |
| Aprovado sem `- ci:`: só o `--previo` recusa, o `docs` não | `test_s1_aprovado_sem_a_linha_ci_so_o_previo_recusa` | linha `ci:` ausente | passa |
| Parecer não commitado: só o `--previo` recusa | `test_s2_parecer_nao_commitado_so_o_previo_recusa` | ausente no HEAD | passa |

## Vermelho antes do verde
`bin/forge-testes --vermelho 1f6fae54 --modulos test_forge_check_pr` terminou com "nenhum teste prova a mudança" (88 "não prova (passa na base)"), inclusive os 4 novos. Esperado: o pedido é só texto de skill e o código de `bin/forge-check` não mudou, então os testes fixam o comportamento que o texto passou a prometer e não têm base vermelha possível. O substituto é a mutação na guarda que o texto descreve (abaixo).

## Mutação manual no que o texto promete
- `bin/forge-check:2531` (`if not parecer_que_aprova(campos)` trocado por `if False and ...`): cai `test_reprovado_a_unica_violacao_e_a_do_veredito`. Morreu.
- `bin/forge-check:2632` (`sem_ci` forçado a vazio): cai um teste da classe (`0 != 1`). Morreu.
Cópia restaurada; árvore limpa.

## CI
`gh pr checks 1559` no head bd6e995b (o `commit:` mais docs de review e segurança): todos concluídos e verdes fora `bateria (espera parecer)`, pendente, que espera este parecer; `bateria (suíte verde, falta parecer)` e `catraca` verdes.
- ci: d8258f80fe2dcb13f2b08e5fac22c15e727288eb verde via bd6e995bfbe3fee6360e32962fc16539ed6e1020
