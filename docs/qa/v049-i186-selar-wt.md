---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-i186-selar-wt
commit: 93003026fd70fc667532dd511040d92b12635ed3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (I-186, 2.º comportamento, PR 1194)

- ci: 93003026fd70fc667532dd511040d92b12635ed3 verde

Diff: `tests/test_forge_dono.py` (pasta_temporaria_fora_das_copias, setUp de SelarConfere, TMPDIR no env de ModeloDeProjeto) e um fragmento de changelog. Sem código de produção: sem mutante a declarar.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| SelarConfere e ModeloDeProjeto passam com TMPDIR ausente, numa cópia em wt/ | 15 testes das duas classes, `env -u TMPDIR` | TMPDIR ausente, cwd em wt/ | passou |
| Passam com TMPDIR dentro de wt/ | idem, `TMPDIR=~/.forge-contrib/wt/_tq` | TMPDIR em wt/ | passou |
| Falham sem a correção (vermelho) | arquivo de teste da base (7a1469ee) nas duas condições | idem | 6 falhas em 15, nas duas (3 testes × 2 classes) |
| No CI nada muda | `pasta_temporaria_fora_das_copias()` fora de wt/ devolve `tempfile.gettempdir()` (visto: `/tmp/claude-0` nos dois) | fora de wt/ | passou |

## Vermelho antes do verde
Rodado à mão, só estas duas classes (ordem do dono de 04/12; `forge-testes --vermelho` não usado), com o teste da base no lugar do novo e a árvore restaurada depois (`git status` limpo):
- `env -u TMPDIR python3 -m unittest tests.test_forge_dono.SelarConfere tests.test_forge_dono.ModeloDeProjeto` na base: `Ran 15 tests ... FAILED (failures=6)` (test_decisao_posterior_com_criterio_passa, test_nao_passa_sem_resposta_barra_e_a_resposta_libera, test_sem_confere_barra_e_a_antiga_passa, em cada classe).
- Mesmo comando com `TMPDIR` dentro de wt/: `FAILED (failures=6)`, os mesmos.
- Com a correção, nas duas condições: `Ran 15 tests ... OK`.

## Cenários e resultado real
CI do head 93003026 (`gh pr checks 1194`): suíte 1 a 10 de 10, instalação, teto de pulados, catraca (conferência), pareceres e passos verdes; `bateria (espera parecer)` pendente por falta do parecer, como previsto. Suíte inteira não rodada aqui (ordem do dono).
