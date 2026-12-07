---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-branch-local
commit: b41d95fbb52a325a916c0a61fd73ed6d026758b2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 SELO-BRANCH-LOCAL (PR 1284, E1.720)

- ci: b41d95fbb52a325a916c0a61fd73ed6d026758b2 verde

Escopo: o selo de parecer (`review`, `seguranca`, `qa`) aceita a branch ausente de `origin` pelo `git ls-remote` com `aviso: commit:` e grava a ponta local no `Revisar-sha:`. Sem rede, branch atrás e etapa `pr` seguem reprovando. Diff lido: `bin/forge-check` (guarda em `estado_do_commit`), `tests/test_selo_e_entrega.py` (classe `SeloDeBranchSoLocal`), `tests/test_etapa_do_brief.py` (asserção invertida), spec de mutante e fragmento. O head do PR (8cc061f8) só soma o parecer de review sobre o `commit:`.

CI do `commit:`: o check-run do sha b41d95fb está verde (suíte 10 partes, teto de pulados, instalação, verificações longas, passos, pareceres), fora `bateria (espera parecer)`, `bateria` e `catraca`, que esperam o parecer e o rótulo; as falhas de `catraca` do mesmo sha são desses checks e o run mais novo de `catraca` passou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Branch só local sela nas 3 etapas de parecer, com aviso e ponta no `Revisar-sha:` | SeloDeBranchSoLocal.test_etapa_de_parecer_com_branch_so_local_sela_e_grava_a_ponta_local | ls-remote vazio | passou; vermelho na base |
| Etapa `pr` segue reprovada | test_etapa_pr_com_branch_so_local_segue_reprovada | etapa fora das de parecer | passou; mutante Q1 morre |
| Sem rede (remoto não conferido) segue reprovada | test_sem_rede_o_remoto_nao_conferido_segue_reprovado | ls-remote que falha | passou; mutante M1 morre |
| Branch atrás em origin segue reprovada | test_branch_atras_no_remoto_segue_reprovada | remoto presente e atrás | passou; mutante Q2 morre |
| Branch nunca enviada vira aviso no `commit` do brief | test_etapa_do_brief (asserção invertida, rc 0 e aviso) | branch apagada do remoto | passou; vermelho na base |

## Vermelho antes do verde
`bin/forge-testes --vermelho 17c9e53d --modulos test_selo_e_entrega,test_etapa_do_brief` (FORGE_SUITE_PROCS=1), rc=0: `contagem: não prova (passa na base)=310; prova (asserção)=2`. Os dois que provam: `SeloDeBranchSoLocal.test_etapa_de_parecer_com_branch_so_local_sela_e_grava_a_ponta_local` e o teste de etapa_do_brief da branch nunca enviada. Os 3 testes de ramo de falha passam na base por desenho (o comportamento antigo já reprovava); a guarda deles vem dos mutantes.

## Mutação
`bin/forge-mutante --cobertura --base 17c9e53d...`: a única guarda mudada (bin/forge-check:9144) tem mutante declarado.
`bin/forge-mutante tests/mutantes/v049-selo-branch-local.json`, rc=0: `M1 · morreu · bin/forge-check:9144`.
Mutantes meus, spec fora do repositório (um por cláusula da condição): Q1 (sem a cláusula da etapa), Q2 (sem `not remota`), Q3 (guarda desligada): os três `morreu`. Sem sobrevivente.

## Cenários e resultado real
Diff conferido contra o escopo: a guarda exige `conferido` (ls-remote respondeu), `not remota` e etapa de parecer; o aviso imprime a ponta de 7 caracteres e o selo grava os 40 no `Revisar-sha:`. Sem bug aberto, sem acessibilidade aplicável (ferramenta de linha de comando).
