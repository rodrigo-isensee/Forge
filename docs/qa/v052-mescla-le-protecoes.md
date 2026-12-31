---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-le-protecoes
commit: b027a79a217535ced2096a86dae5e58cc7f63701
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, leitura das proteções antes da junção automática (PR 2050)

Aprovado, sem achado. Cada recusa pedida para antes da junção, com motivo e próximo passo, e o caso bom junta. Tudo com o `gh` e o `forge-check` falsos dos testes: nada foi juntado, ligado nem mudado no servidor.

afrouxamento real: não. O diff só acrescenta uma recusa na releitura do `--disparo`; a junção à mão não passa por ela. O `gh` falso de `tests/test_fechar.py` ganhou respostas para as três leituras novas, presas às formas novas; a leitura antiga das regras e a dos check-runs seguem servidas como antes.

- ci: b027a79a217535ced2096a86dae5e58cc7f63701 verde

## Critério → teste → resultado
| Critério (E900.1468) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem check exigido recusa | `test_nenhum_check...`, `test_um_dos_checks...` | nenhum, um a menos | passou |
| Check verde de outro aplicativo recusa | `test_check_verde_de_outro...`, `test_execucao_de_outro...`, `test_check_sem_aplicativo...`, `test_exigido_sem_aplicativo...` | sozinho, ao lado do certo, ausente | passou |
| Quem passa por cima recusa | `test_quem_passa_por_cima...`, `test_ruleset_sem_a_lista...` | cada ruleset, lista ausente | passou |
| Leitura que falha recusa | `test_leitura_que_falha_recusa`, S6 | as três leituras | passou |
| Volta incompleta ou paginada recusa | `test_pagina_cheia...`, `test_lista_de_checks_menor...`, S7 | 100 regras, total maior que a lista | passou |
| Ruleset desativado recusa | S1 | o servidor deixa de listar a regra | passou |
| Caso bom junta | `test_develop_protegida_junta...`, S8 | execução pulada, exigido a mais | passou |
| Cada recusa diz o motivo e o que fazer | frases conferidas nos testes e nas sondas | as recusas do passo 6 | passou: todas acabam em "vai ao merge manual" |
| Testes novos falham na base | `forge-testes --vermelho` | n/a | 15 de 17; ver abaixo |

## Sondas
- S1 · regras vazias, como com todos os rulesets desativados · espera: recusa · obtido: recusa, o servidor não exige o check bateria
- S2 · execução mais nova em andamento · espera: recusa · obtido: recusa, lido in_progress
- S3 · execução mais nova neutral · espera: recusa · obtido: recusa, lido completed/neutral
- S4 · exigido só com execução pulada · espera: recusa · obtido: recusa, lido ausente
- S5 · bypass_actors como texto · espera: recusa · obtido: recusa por leitura incompleta
- S6 · regras voltam como objeto de erro · espera: recusa · obtido: recusa, não li inteiras as regras
- S7 · check-runs sem total_count · espera: recusa · obtido: recusa, não li inteiros os aplicativos
- S8 · quarto check exigido, presente e verde · espera: junta · obtido: juntou uma vez

## Limite das sondas
O desativado foi simulado pela resposta sem a regra. Um ruleset desativado que não traz os checks exigidos (o que só impede apagar, por exemplo) some da resposta e a leitura não o nota; o corte pede os checks, o aplicativo e quem passa por cima, e não a lista de regras.

## Vermelho antes do verde
`bin/forge-testes --vermelho 5f60e66e79c07aea58cabb32b087ead044cbdf11 --modulos test_mescla_le_protecoes` (rodada como root):

```
vermelho: base=5f60e66e79c0 head=b027a79a2175 módulos=test_mescla_le_protecoes (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-mescla-le-protecoes.md
mantidos no HEAD: tests/mutantes/v052-mescla-le-protecoes.json, tests/test_fechar.py, tests/test_mescla_le_protecoes.py
contagem: não prova (passa na base)=2; prova (asserção)=15
```

Os 17 passam no head. Os 2 que passam na base guardam o que não muda: `test_a_juncao_a_mao_nao_le_nada_disso` (a junção à mão) e `test_vale_a_execucao_mais_nova_fora_de_pulada` (junta), este provado pelos mutantes M13 e M14.

## Mutação
`bin/forge-mutante` não rodou aqui: a ferramenta recusou em todas as tentativas, por cerca de 35 minutos, com a máquina acima do teto (CPU estrangulada no cgroup, na última também memória abaixo de 4 GB). Vale o check-run `mutação (specs do diff) (tests/mutantes/v052-mescla-le-protecoes.json)` do head, concluído com sucesso (run 52992799248, job 164088732102). `forge-mutante --cobertura --base 5f60e66e79c07aea58cabb32b087ead044cbdf11` lista as linhas de guarda mudadas como cobertas por M1 a M15.

## CI
`gh pr checks 2050` no head: as dez partes da suíte, passos, instalação no 3.14, mutação e catraca concluídos e verdes; pendente só o que espera o parecer.
