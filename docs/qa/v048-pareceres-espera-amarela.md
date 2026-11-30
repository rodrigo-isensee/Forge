---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-espera-amarela
commit: d08b96aa8d57ad4eecca2c414ce5efd441a0396f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 (PR 1031, PARECERES-ESPERA-AMARELA, E14.562, volta 1, delta)

- ci: d08b96aa8d57ad4eecca2c414ce5efd441a0396f verde

Delta lido com `forge-check parecer delta` (intervalo 3d77cc5c..d08b96aa; no domínio: tests/catraca.py, tests/test_catraca.py, tests/test_reval_delta.py e as duas specs de mutantes).

## Achados
- A2 (recomendado) tests/test_catraca.py:4946 · test_review_desatualizado_e_seguranca_reprovada_de_antes_sai_3 segue passando na base (`--vermelho`: "não prova (passa na base)"); o comentário "a base saía 1" é falso: a base já devolve rc 3 para tests/test_novo.py. Só o E6 o cobre. Corrigir o comentário ou afirmar algo que a base não faz.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 anterior: README.md na volta só de texto não derruba a guarda de citações | tests.test_reval_delta (lista `_NOME`, tests/test_catraca.py 1 → 2) e test_reprovado_com_volta_so_em_documentacao_sai_3 | citação de caminho de texto | passou; A1 resolvido |
| A3 anterior: commit seguido do revert não é volta (rc 1) | test_reprovado_com_commit_e_o_revert_dele_sai_1 | delta líquido vazio | passou; prova (falha na base); A3 resolvido |
| revert e outro arquivo mudado depois: rc 3 | test_revert_com_outro_arquivo_mudado_depois_sai_3 | revert mais arquivo novo | passou; passa na base (comportamento mantido, guardado pelo E5 e E6) |
| `git diff` que falha é defeito, não espera | test_volta_do_autor_com_diff_que_falha_e_defeito | diff com código 128 | passou; prova (falha na base); guardado pelo E8 |
| volta só fora do domínio do tipo: rc 3 | test_review_desatualizado_e_seguranca_reprovada_de_antes_sai_3 | portão ausente junto | passou (A2: não prova na base) |

## Cenários e resultado real
- CI do head d08b96aa: run 46305296886, `gh pr checks` sem item vermelho ou pendente (suíte 1/5 a 5/5, bateria (pareceres, passos, verificações longas, python 3.14), instalação, teto de pulados, catraca (conferência e espera rótulo) em pass).
- Local, no d08b96aa: `python3 -m unittest tests.test_catraca tests.test_reval_delta tests.test_ci_local`: Ran 554 tests, OK.
- Vermelho: `bin/forge-testes --vermelho e20cca06 --modulos tests.test_catraca --prazo 1200`, rc 0, `vermelho: base=e20cca060829 head=d08b96aa8d57 módulos=test_catraca`: 2 provam por asserção (test_reprovado_com_commit_e_o_revert_dele_sai_1 e test_volta_do_autor_com_diff_que_falha_e_defeito, H=ok B=falha); 464 não provam (passam na base), entre eles os dois do A2 e o do revert com outro arquivo.
- Mutação: `bin/forge-mutante --processos 2 tests/mutantes/v048-pareceres-espera-amarela.json tests/mutantes/v048-pareceres-espera-amarela-2.json`, rc 0: E1 a E9 `morreu` (E8 em tests/catraca.py:2163; E5, E6, E7 e E9 em :2166). As linhas de guarda mudadas no diff (`and n in mudados` e o `if cod` do diff) têm mutante (E5, E6, E9 e E8).
- Sem skip novo; sem acessibilidade nem E2E (controle de CI).
