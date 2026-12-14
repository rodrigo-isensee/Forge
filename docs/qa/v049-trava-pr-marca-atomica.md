---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-trava-pr-marca-atomica
commit: 54912ba914e0e4363c4732d05170b224d1026db9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 trava do PR, marca atômica do gh falso (PR 1459, E1.2012)

Diff de 54912ba9 contra a base: `tests/test_fechar_trava_pr.py` (2 linhas, o gh falso `GH_PRESO_NO_MERGE`) e o fragmento `changelog.d/v049-trava-pr-marca-atomica.md`. Nenhum código de produção mudou. O head remoto 603dd6ae só soma o parecer de review.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.2012: o gh falso grava a marca num temporário e a renomeia; o teste que espera a marca nunca a lê vazia | `TravaPorPr.test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho` | leitura da marca no instante da criação (arquivo vazio, `int('')`) | passou |
| Comportamento da trava intacto (A1/S1: TERM ao pai espera o filho preso no `gh pr merge`) | os 19 testes de `tests.test_fechar_trava_pr` | trava viva com o filho vivo; saída 143 só depois de soltar | passou (3 execuções seguidas, 19 testes, rc=0) |

## Cenários e resultado real
- Vermelho antes do verde: não se aplica no sentido usual. A mudança corrige instabilidade do auxiliar de teste (corrida, não determinística), sem regra nova nem código de produção; um teste que cai de forma determinística na base não existe. Em troca, mutação no diff.
- Mutação no diff: removida a renomeação (a marca fica só como `.tmp`). O teste acima falhou: `AssertionError ... o filho do 2b não chegou ao gh pr merge` (120 s, `FAILED (failures=1)`). Mutante morto; a árvore voltou ao head (`git status` limpo).
- Execução local: `python3 -m unittest tests.test_fechar_trava_pr` três vezes, `Ran 19 tests ... OK` (49 s, 51 s, 28 s). Nenhum teste pulado.
- Sem E2E, contrato de API nem acessibilidade: o diff só toca um auxiliar de teste.
- A suíte inteira roda no CI do PR: run 49211663409 do sha 54912ba9, concluído com sucesso (suíte 1 a 10 de 10, verificações longas, python 3.14, teto de pulados, passos, pareceres e instalação verdes); só `bateria (espera parecer)` esperava, como previsto.
- ci: 54912ba914e0e4363c4732d05170b224d1026db9 verde
- suíte: bateria rc=0 módulos=tests.test_fechar_trava_pr
