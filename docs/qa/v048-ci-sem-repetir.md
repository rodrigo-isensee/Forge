---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: a55f240f6ab5cc3cda108d0d6525d65c5413e07e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-ci-sem-repetir (PR 1015, E14.586, volta 3)

Aprovado. O delta 399bd85e..a55f240f (E14.517) é a guarda do `ci.yml` (linhas 279-282), as duas specs de mutantes e um teste novo. Os achados bloqueantes da volta 2 (A3, A4, A5) estão resolvidos; as voltas 1 e 2 (A1 sem_manutencao, A2 ids de mutantes) seguem corrigidas.
- ci: a55f240f6ab5cc3cda108d0d6525d65c5413e07e verde

## Delta → teste → resultado
| Mudança | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3 M8 reescrito para o grep pelo nome | test_qualquer_outro_caminho_roda_a_suite_inteira | parecer citado em tests/ | M8 morre |
| A4 M5 declarado equivalente com justificativa | test_cada_guarda_do_envio_derruba_a_prova | commit ausente | M5 equivalente: o git diff falha e a falha fechada cobre; aceito |
| A5 falha fechada do git diff com mutante M28 | test_git_diff_que_imprime_um_parecer_e_sai_com_1_deixa_a_prova_falsa | lista parcial impressa com rc 1 | passou; M28 morre |
| remoção do break de so_parecer e do grep pelo caminho inteiro | n/a (linhas removidas, sem guarda a mutar) | n/a | equivalentes (Q1, Q4 da volta 2): o grep pelo nome contém o caminho e o laço não reinicia so_parecer |

## Vermelho e mutação
`python3 -m unittest tests.test_ci_workflow tests.test_ambiente_git.LeituraEstatica`: 22 testes OK.

`bin/forge-mutante` das duas specs, `--processos 4` (rev=a55f240f6ab5): M1-M4, M6-M28 morreram, M5 equivalente declarado, nenhum sobrevivente.

Vermelho do teste novo: o módulo e o passo não existem na base (origin/develop), então o teste não roda lá; o M28 (`|| true` no lugar da falha fechada) prova a queda sem a guarda.
