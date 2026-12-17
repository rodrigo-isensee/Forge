---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-bateria-dispatch-sem-parecer
commit: cbb6ddd38650986464f40346f4fa6ee2248e41f8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049-ci-bateria-dispatch-sem-parecer (E1.2586, PR 1563)

- ci: cbb6ddd38650986464f40346f4fa6ee2248e41f8 verde
`gh pr checks 1563` no head: tudo pass fora `bateria (espera parecer)` e `catraca (espera rótulo)` (esperam parecer e rótulo; o merge os exige).

## Achados
- A1 (recomendado) .github/workflows/ci.yml:874 · O comentário cita docs/security/ataques-mescla-automatica-develop.md, que não existe na árvore; o AT1 fica sem fonte lida. Criar o doc ou apontar o que existe.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Fora de PR o agregador nunca se chama `bateria` | `BateriaForaDePrNaoTemONomeExigido.test_fora_de_pr_nunca_tem_o_nome_exato_nem_o_de_espera` (5 eventos x 4 resultados) | dispatch, push, schedule, evento vazio | passou; vermelho na base por asserção |
| Em PR com tudo verde o nome segue `bateria` | `test_em_pr_com_tudo_verde_o_nome_e_o_exigido` | nome do ruleset | passou (já passa na base: guarda de não regressão) |
| Em PR sem parecer o nome segue o da espera | `test_em_pr_sem_o_parecer_o_nome_segue_o_da_espera` | amarelo barra a junção | passou (idem) |
| Fora de PR o pulo de pareceres segue aceito | `test_a_rodada_fora_de_pr_ainda_aceita_o_pulo_do_job_de_pareceres` | push na develop não quebra | passou (idem; teste de texto) |
| Mutante do nome exigido (espera-amarela) realinhado | spec v049-espera-amarela | nome exigido | morreu |

## Cenários e resultado real
1. Vermelho antes do verde: `bin/forge-testes --vermelho bd671ab843c37e6c488045da56bd6206873bc16e --modulos test_ci_workflow`, rc=0:
   `vermelho: base=bd671ab843c3 head=cbb6ddd38650 módulos=test_ci_workflow (restrito por --modulos)`
   `...BateriaForaDePrNaoTemONomeExigido.test_fora_de_pr_nunca_tem_o_nome_exato_nem_o_de_espera · H=ok · B=falha · prova (asserção)`
   `contagem: não prova (passa na base)=50; prova (asserção)=1`. A falha na base é de asserção, não de carga.
2. Mutantes da spec nova (`bin/forge-mutante tests/mutantes/v049-ci-bateria-dispatch.json`, rev=cbb6ddd38650): os 3 mutantes morreram, todos em ci.yml:873 (remover o prefixo, restringir ao push, esvaziar o sufixo). Uma linha de guarda mudada, três mutantes: cobre a linha.
3. Mutante do nome exigido realinhado (`bin/forge-mutante tests/mutantes/v049-espera-amarela.json`): os 11 mutantes morreram, o do nome em ci.yml:873 inclusive (o `de` agora inclui o prefixo novo e bate no texto).
4. `tests/test_ci_local.py:1218`: a regex aceita o prefixo opcional e segue conferindo o resto da condição; coberto pelo CI (suíte partes 1 a 10 verdes).
5. `python3 -m unittest tests.test_forge.AntiDuplicacao`: Ran 2 tests, OK.
6. AT2 e branches: catraca.yml só tem gatilho pull_request e espera.yml não tem dispatch nem check exigido fora de PR; nenhum dos dois produz nome exigido fora de PR. O push do ci.yml fica em develop, homolog e main e agora sai como `bateria (fora de PR)`. Sem achado.
7. Janela de carga: cpu.pressure não existe no cgroup; carga lida pelo forge-mutante (load1/nproc 0.00, teto 0.75; 10,9 GB livres). A mutação rodou local; o CI também rodou as duas specs (pass).
