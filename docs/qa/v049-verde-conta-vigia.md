---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-verde-conta-vigia
commit: 62e6c7665d5bc401511b7b94af8582c7ba9c5ab9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-verde-conta-vigia (PR 1165, E1.85)

- ci: 62e6c7665d5bc401511b7b94af8582c7ba9c5ab9 verde

## Escopo
Diff da entrega (9b5679d6..62e6c766): `bin/forge-vigiar-ci` (corte V1: exigidos lidos do ruleset e da proteção clássica do destino, nome de espera nunca cobre o exigido com `fim=espera` rc 3, exigido só em SUCCESS, regras não lidas dão `fim=erro` rc 2, `--exige` soma), `tests/test_vigiar_ci.py`, 3 specs novas e 4 specs v048 realinhadas, `skills/esperar-estado/envio-longo.md`, fragmento. A suíte inteira não foi rodada aqui; vale o CI do head.

## Critério (ataque do desenho) -> teste -> resultado
| Ataque | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 job removido | `test_exigido_do_ruleset_ausente_segura_a_espera` | exigido ausente do rollup | vermelho na base, verde no head |
| A2 job com nome de espera fixo | `test_nome_de_espera_fixo_no_job_nao_e_verde`, `test_espera_de_parecer_sem_o_exigido_sai_espera_rc3` | espera concluída sem o exigido | idem |
| A3 pulado ou neutro | `test_exigido_em_skipped_ou_neutral_e_vermelho` | só SUCCESS vale | idem (exceção na base) |
| A4 regras sem rede ou fora da forma | `test_regras_sem_rede_sai_erro_2`, `test_regras_404_ou_fora_da_forma_sai_erro_2`, `test_destino_fora_da_forma_sai_erro_2_sem_ler_as_regras`, `test_protecao_sem_permissao_avisa_e_segue` | lista nunca vazia por falha | idem |
| A5 PR não lido | `test_gh_que_falha_ou_resposta_ilegivel_sai_com_2` | já fechado na base (F2, fora do corte V1) | verde nos dois, esperado |
| A6 sufixo de matriz | `test_sufixo_de_matriz_nao_cobre_o_exigido` | igualdade exata do nome | vermelho na base, verde no head |
| `--exige` soma | `test_exige_soma_aos_do_ruleset` | soma, não troca | idem |

## Vermelho antes do verde
`bin/forge-testes --vermelho 9b5679d64754056e81037e713141bf01a19a0199 --modulos test_vigiar_ci`, rc=0:
```
vermelho: base=9b5679d64754 head=62e6c7665d5b módulos=test_vigiar_ci (restrito por --modulos)
revertidos à base: bin/forge-vigiar-ci, changelog.d/v049-verde-conta-vigia.md, skills/esperar-estado/envio-longo.md
contagem: não prova (passa na base)=5; prova (asserção)=27; prova (exceção)=3
```
Os 5 que passam na base guardam comportamento preservado (alvo inválido, gh que falha, sem gh, agregadores iguais aos dos workflows, caminho sem estado), não regra nova.

## Cobertura de mutantes
`bin/forge-mutante --cobertura --base 9b5679d6`: toda linha de guarda mudada em `bin/forge-vigiar-ci` sai `coberta`; sobra só `isenta` em `:120(base)` (linha apagada; o `--exige` que soma é provado pelo M25 realinhado, `test_exige_soma_aos_do_ruleset`). As 4 specs v048 saem "spec editada", conferidas na rodada abaixo.

## Mutantes
Specs novas (`bin/forge-mutante` com `v049-verde-conta-vigia.json`, `-2` e `-3`), rc=0: M1 a M19, todos `morreu` (M3, M8, M17 e M19 por erro do teste declarado sob o mutante, com o controle verde, que vale como morte). Nenhum sobrevivente.

Specs v048-vigiar-ci realinhadas (`v048-vigiar-ci.json`, `-2`, `-3`, `-4`), rc=0: M1 a M25, todos `morreu` (M13, M14 e M15 por erro, idem). Nenhum sobrevivente.

Desvio de processo: a rodada das specs v048 começou com a carga em 9,26 (acima do limite 8 da ordem do dono), porque a checagem e o comando ficaram na mesma chamada e o comando rodou mesmo com a checagem falha; terminou em cerca de 3 min, com timeout de 580 s e sem laço sem fim. A rodada das specs novas começou com carga baixa. O aviso `pesado: semáforo indisponível no sandbox` apareceu nas duas.

## CI do head
`gh pr checks 1165` no head 62e6c766 (head conferido com `gh pr view`): todos os checks verdes, incluindo as 10 partes da suíte, `catraca` e `catraca (conferência)`; só `bateria (espera parecer)` pendente (espera este parecer). Os `skipping` são jobs de push na develop.

## Veredito
Aprovado. Todo ataque do desenho que cabe no V1 tem teste visto vermelho na base e verde no head, e nenhum mutante sobrevive.
