---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-estado-sem-tmpdir
commit: e1be4bb1efcb9ce2cb321643e842e44509213314
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049 (E1.2687, PR 1580, skill esperar-estado sem a receita com TMPDIR)

## Achados
- A1 (bloqueante) tests/test_forge.py:8292 · Confirmo o A1 do review: esperar-estado saiu de DESCRICOES e o `test_formas_do_recuo` só olha `XDG_CACHE_HOME=...$`; um `$TMPDIR` solto em prosa na skill passa. Volte a checar o arquivo todo (fora da frase da linha 39).

## Tabela obrigação -> teste -> resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Receita nova com caminho literal, sem variável | `TmpdirComRecuo.test_formas_do_recuo` | XDG_CACHE_HOME sem `$` | passa (CI) |
| Receita passa sob o hook `conformidade` | `test_pq_sem_variavel_skills` | comando ao lado de gh pr create | passa (CI; 8 testes OK à mão) |
| Nenhum `$TMPDIR` sem recuo no arquivo inteiro da skill (guarda da base) | `test_nenhum_tmpdir_sem_recuo` | prosa com `$TMPDIR` | **perdida**: arquivo saiu da lista |
| Mutante M3 morre com o texto antigo | `tmpdir-com-recuo.json` M3 | volta de `${TMPDIR:-/tmp}` | CI "mutação (specs do diff)" pass; à mão sem veredito (semáforo, carga 1.00 acima do teto 0.75) |

## Sonda (rodada por mim no head e1be4bb1)
S1: inseri na skill, após a linha 36, "Pasta do log, se faltar: `$TMPDIR/forge`." e rodei `python3 -m unittest tests.test_forge.TmpdirComRecuo tests.test_pq_sem_variavel_skills`: `Ran 8 tests ... OK`. Na base, o mesmo texto derrubava `test_nenhum_tmpdir_sem_recuo` (relato do review, não rerrodado por mim). A guarda afrouxou. Árvore restaurada depois.

## Parecer
Reprovado. **afrouxamento real: sim.** A troca do valor esperado no teste e no M3 acompanha o texto novo e não afrouxa; o que afrouxa é a saída da esperar-estado de DESCRICOES. A receita nova é correta sob o hook (o review a rodou no `decidir` real; o CI cobre o teste). Correção de uma linha, do autor.

- ci: e1be4bb1efcb9ce2cb321643e842e44509213314 verde
Check-runs do e1be4bb1 todos success, fora os skipped do push na develop e os três que esperam o parecer (bateria dos pareceres, bateria, catraca).
