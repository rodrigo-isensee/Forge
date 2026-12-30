---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: 492ff411752b3061b42b15e591baacd6240a0b1e
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 2
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o envio só de parecer não repete a suíte (E900.1165, PR 2015)

- ci: 492ff411752b3061b42b15e591baacd6240a0b1e verde

CI do head lido antes dos pareceres: tudo verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes.

Este texto substitui a primeira publicação (aprovado), do mesmo head: faltavam os cenários 24 e 25, que reproduzi depois de ler as reprovações de review e de segurança no PR.

afrouxamento real: sim. A busca em até 10 commits passa por cima de rodada vermelha e aceita um verde mais antigo, em casos em que a develop roda a suíte (cenários 24 e 25). Corrigidos os dois, resta aceitar o run aberto com a suíte já verde, e a base comparada fica mais estrita (cenário 9). O rótulo é decisão do dono.

## Achados

- A1 (recomendado) .github/workflows/ci.yml:322 · com parte já `failure` e run aberto, o passo espera o run fechar (até 20 min) para então rodar a suíte; sonda, cenário 6: 12 min de espera sem chance de prova. Falha fechada, custa só tempo.
- A2 (bloqueante) .github/workflows/ci.yml:313 · reproduzido, cenário 24: código verde, rodada do 1.º parecer com parte `failure`, 2.º parecer, mesma develop: a branch dá `provada=true` pelo run do código; a develop roda a suíte. Vermelho deixa de forçar a suíte.
- A3 (bloqueante) .github/workflows/ci.yml:299 · reproduzido, cenário 25: compara os heads, não o merge testado; após `merge -s ours` da develop com rodada vermelha, o parecer seguinte dá `provada=true` pelo verde antigo, com merge de teste diferente. A develop roda a suíte.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O-1 parecer com a suíte rodando espera o fim | sonda 1; `test_rodada_em_curso_e_esperada_e_so_o_verde_dela_vale` | run aberto | passou |
| O-2 rodada verde, fechada ou aberta, vale | sondas 2 e 3; `test_rodada_em_curso_com_a_suite_ja_verde_vale_sem_esperar` | 11 de 11 jobs | passou |
| O-3 vermelha ou cancelada: a suíte roda | sondas 4 a 8 e 24; o mesmo teste de O-1 | parte `failure` ou `cancelled` | falhou (sonda 24) |
| O-4 develop andou: a mistura é testada | sondas 9 e 10; `test_a_base_e_a_do_merge_de_teste_e_nao_a_do_evento` | base do evento velha | passou |
| O-5 atrás de outros pareceres | sondas 11 a 16; `test_pareceres_em_sequencia_usam_a_rodada_do_codigo`, `test_codigo_entre_a_rodada_verde_e_o_parecer_roda_a_suite` | 9 pareceres vale, 10 não; código no meio não | passou |
| O-6 prazo de 20 min | sondas 17 a 19; `test_a_espera_tem_prazo_e_estado_ilegivel_nao_espera` | verde no min 20 vale, no 21 não | passou |
| O-7 em dúvida, a suíte roda | sondas 20 a 23 e 25; `test_o_run_anterior_precisa_servir` | API ilegível, sem artefato, estado fora da lista, base comum mudada | falhou (sonda 25) |

## Cenários e resultado real

Sonda própria (fora do repositório): o `run:` do passo `arvore` extraído de `origin/develop` (7c3969153; `ci.yml` e `ci-reaproveita.py` iguais aos da Base-sha) e do head, com `bash -e`, repositório git temporário, `gh` falso e `sleep` falso que avança o `SECONDS` do shell (o prazo de 1200 s é o do arquivo). "PULA" = `provada=true`. Todas as execuções saíram com rc 0.

| # | Cenário (envio só de parecer) | develop | branch |
|---|---|---|---|
| 1 | suíte rodando, verde no min 8 | RODA | PULA, 8 min |
| 2 | rodada fechada verde | PULA | PULA |
| 3 | suíte verde, run aberto | RODA | PULA |
| 4 | fechada vermelha | RODA | RODA |
| 5 | rodando, fecha vermelha no min 5 | RODA | RODA, 5 min |
| 6 | parte vermelha, run aberto até o min 12 | RODA | RODA, 12 min |
| 7 | fechada cancelada | RODA | RODA |
| 8 | rodando, cancelada no min 3 | RODA | RODA, 3 min |
| 9 | develop andou, base do evento velha | PULA | RODA |
| 10 | develop andou, parecer anterior já rodou na ponta nova | RODA | PULA |
| 11 | atrás de 3 pareceres sem rodada | RODA | PULA |
| 12 | atrás de 3 pareceres com rodada cancelada | RODA | PULA |
| 13 | código vermelho, parecer do meio verde | PULA | PULA |
| 14 | atrás de 9 pareceres | RODA | PULA |
| 15 | atrás de 10 pareceres | RODA | RODA |
| 16 | código entre a rodada verde e o parecer | RODA | RODA |
| 17 | nunca termina | RODA | RODA, 20 min |
| 18 | verde no min 20 | RODA | PULA, 20 min |
| 19 | verde no min 21 | RODA | RODA, 20 min |
| 20 | status ilegível | RODA | RODA |
| 21 | jobs ilegíveis, run aberto | RODA | RODA, 20 min |
| 22 | rodada na fila, base ainda não gravada | RODA | RODA, sem espera |
| 23 | run em `waiting` | RODA | RODA |
| 24 | código verde, parecer 1 vermelho, parecer 2 | RODA | PULA |
| 25 | `merge -s ours` da develop com rodada vermelha, mesma ponta, parecer | RODA | PULA |

Passos dos cenários que falham (mesma ponta da develop em todos os runs):

- 24: rodada verde no commit do código; envio do parecer 1, cuja rodada fecha com parte em `failure`; envio do parecer 2. Esperado `provada=false`; obtido `true`.
- 25: a develop ganha um arquivo; rodada verde no commit do código; a branch junta a develop com `git merge -s ours` (árvore igual), e a rodada desse head fecha vermelha; envio de um parecer. O `git merge-tree` do código e o do head atual sobre a develop diferem. Esperado `provada=false`; obtido `true`.
- Correção: dono `devops-engineer`. Cada caso pede teste vermelho antes do verde e mutante declarado.

- Cenário 9: o furo descrito no PR se reproduz na develop e fecha no head.
- Cenário 22: se o parecer chega antes de a rodada do código gravar o artefato da base, não há espera e a suíte roda. É o lado seguro.
- Prazo: o limite do job é 25 min, acima dos 20 de espera. Job vencido ou em falha pula as partes e reprova o agregador; não há verde sem suíte por esse caminho.
- Junção na develop: o diff não muda o `arvore-envio` nem o `scripts/arvore-testada.py`; não há o que retestar nela.

## Testes, vermelho e mutação

- `python3 -m unittest tests.test_ci_workflow`: `Ran 83 tests in 115.700s`, `OK`.
- `bin/forge-testes --vermelho 5aaf8f115f4a89cade139088033f58fe03ecf8c1 --modulos test_ci_workflow` (saída 0; o `tail` usado cortou a linha de cabeçalho):

```
ReaproveitaSoDeEnvioSoDeParecer.test_a_base_e_a_do_merge_de_teste_e_nao_a_do_evento · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_a_espera_tem_prazo_e_estado_ilegivel_nao_espera · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_o_envio_grava_a_base_que_testou · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_pareceres_em_sequencia_usam_a_rodada_do_codigo · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_rodada_em_curso_com_a_suite_ja_verde_vale_sem_esperar · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_rodada_em_curso_e_esperada_e_so_o_verde_dela_vale · H=ok · B=falha · prova (asserção)
ReaproveitaSoDeEnvioSoDeParecer.test_so_parecer_de_classe_reaproveita_e_a_consulta_confere · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=76; prova (asserção)=7
```

- Mutação: a do CI no head, `mutação (specs do diff)` verde nas três specs (`v052-ci-sem-teste-repetido`, `v048-ci-sem-repetir`, `v048-ci-sem-repetir-2`). Não rodei mutante local (máquina carregada).
- `bin/forge-mutante --cobertura --base 5aaf8f115f4a89cade139088033f58fe03ecf8c1`: rc 0. A única linha `texto sem mutante` (`ci.yml:331`) alimenta o conteúdo do arquivo do artefato; quem decide é o nome dele, que tem mutante declarado. Cada `de` das três specs ocorre uma vez no arquivo alvo.

## Medida do corpo do PR, por amostra (só leitura)

- PR 1990: a rodada do código (52662180119) fechou verde às 02:34; o parecer seguinte (52664654502) reaproveitou, partes em cerca de 10 s; o outro (52664817871), dois minutos depois, com aquele ainda aberto, repetiu as 10 partes (6 a 9 min cada). Confere com o que o PR descreve.
- PR 1998: a última rodada é de 13:16 e a junção de 13:41; entre elas há quatro envios na develop (13:20 a 13:21). Confere.
- Não conferi: os totais (73, 62, 3.816 min) e os 10 de 28 sobre outra develop, que o PR declara como simulação e estimativa.

## Fora deste parecer

Acessibilidade e E2E de interface: não se aplicam (sem tela). A espera não rodou no GitHub de verdade, só com `gh` e `sleep` falsos.
