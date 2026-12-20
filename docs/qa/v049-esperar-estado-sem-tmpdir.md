---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-estado-sem-tmpdir
commit: 1a076e9355a463545bacdd6d5781302d088b3456
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049 (E1.2690, PR 1580, revalidação da volta 1)

Delta lido com `forge-check parecer delta` (e1be4bb1..17c3c87): `tests/test_forge.py` e `tests/mutantes/tmpdir-com-recuo.json`. Nenhum arquivo de produção mudou; o 17c3c87 acrescenta só o parecer do review.

## Tabela obrigação -> teste -> resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA anterior: nenhum `$TMPDIR` na esperar-estado inteira, fora da frase do envio | `TmpdirComRecuo.test_formas_do_recuo` (via `tmpdir_na_esperar`) | `$TMPDIR` em prosa; a frase do envio aparece exatamente 1 vez | passa (à mão e no CI) |
| A sonda S1 (linha com `$TMPDIR/forge` após a linha 36) é pega | `TmpdirComRecuo.test_sonda_s1_tmpdir_em_prosa` | texto com 1 ocorrência fora da frase; linha 36 ancorada | passa |
| Receita sob o hook `conformidade` | `test_pq_sem_variavel_skills` | comando ao lado de gh pr create | passa |
| Mutante do último item do JSON (volta de `$TMPDIR/gh` em prosa) morre | `tmpdir-com-recuo.json` (mutante do diff) | `$TMPDIR` fora da frase do envio | morre |

## Provas
- À mão, no head: `python3 -m unittest tests.test_forge.TmpdirComRecuo tests.test_pq_sem_variavel_skills` deu `Ran 9 tests ... OK`.
- Mutante novo à mão: troquei "Cache do `gh` só de leitura: " por "... (ou `$TMPDIR/gh`): " em skills/esperar-estado/SKILL.md; `test_formas_do_recuo` deu `FAILED (failures=1)`, com a lista trazendo uma ocorrência. Árvore restaurada.
- `bin/forge-mutante tests/mutantes/tmpdir-com-recuo.json --base e1be4bb1`: sem veredito, a máquina estava acima do teto (`load1/nproc 1.00 no teto 0.75`; semáforo indisponível no sandbox). Nada executou. Valem o mutante novo à mão e o check "mutação (specs do diff) (tests/mutantes/tmpdir-com-recuo.json)", success no head 1a076e93.
- A sonda e o mutante novo batem com o que o review c17f30e pediu; a guarda voltou a cobrir a skill inteira, e a esperar-estado fora de DESCRICOES não perde a proteção.

## Parecer
Aprovado. O A1 anterior está corrigido. **afrouxamento real: não.** A guarda ficou mais estreita que a da base só na frase do envio, que só proíbe a expansão e não manda caminho, e o teste conta essa frase (exatamente 1), então apagar ou duplicar a frase também derruba.

- ci: 1a076e9355a463545bacdd6d5781302d088b3456 verde
Check-runs do 1a076e93 todos success (suíte 1 a 10, mutação, instalação, catraca, bateria passos/3.14/verificações longas), fora os skipped do push na develop. O run do 17c3c87 (só docs/reviews/) segue em andamento e não entra.
