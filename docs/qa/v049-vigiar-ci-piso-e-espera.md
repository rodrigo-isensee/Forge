---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-piso-e-espera
commit: 80c2261e2fd261ce3a824571472ab7892bf485a2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049 vigiar-ci-piso-e-espera (E1.4153, PR 1840)

- ci: 80c2261e2fd261ce3a824571472ab7892bf485a2 verde

afrouxamento real: não. A única saída esperada que mudou em teste já aprovado passou de `fim=verde` para `fim=verde; a proteção de develop não foi lida: pode faltar um exigido`: o código de saída segue 0, a comparação segue sendo a saída inteira, e o texto novo é mais específico. A leitura verde com mergeable UNKNOWN deixou de somar na conta da parcial, mas o verde ainda exige MERGEABLE e os exigidos em success, com os tetos de 10 (UNKNOWN) e 720 (total).

Runs 52145619619 (CI) e 52145619641 (catraca), head 80c2261e: suíte, 4 pernas de mutação, python 3.14, instalação, teto de pulados e `bateria (pareceres)` em pass; pendente só o status de espera do parecer. Em fail estão `catraca` e o job dela, `catraca (conferência)`, por um motivo: `R-CONFORMIDADE`, valor esperado trocado em `VigiarCi.test_protecao_sem_permissao_avisa_e_segue` depois do head aprovado e6e6d153. Pede o rótulo `afrouxa-regra`, que é do dono; a linha acima é o insumo.

Aprovado. Revalidado só o que mudou desde e6e6d153, sem o merge da develop. O achado A1 anterior (a parcial contava leitura com mergeable UNKNOWN) está corrigido.

## Achados
- A2 (recomendado) bin/forge-vigiar-ci:158 · 404 `Required status checks not enabled` conta como proteção não lida: com ruleset, o verde sai com a dúvida; sem ruleset, `fim=incerto`. Vem da 1.ª rodada, reproduzido só no gh falso; a resposta real do GitHub nesse caso não foi verificada.

## Critério → teste → resultado (o que mudou)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| UNKNOWN não conta como exigido ausente | Incerto.test_verde_com_mergeable_unknown_nao_conta_como_exigido_ausente; sonda | 39 + 1 + 39 leituras; 720.ª | passou; vermelho em e6e6d153 |
| O verde diz a proteção não lida | VigiarCi.test_protecao_sem_permissao_avisa_e_segue | 403 e 404 com ruleset | passou; vermelho em e6e6d153 |
| Sem ruleset nem `--exige` não há verde; com `--exige` há, com a dúvida | Incerto.test_exigidos_desconhecidos_nunca_dao_verde | ruleset vazio | passou; vermelho em e6e6d153 |
| A lista parcial não usa o teto da vazia | VigiarCi.test_exigido_ausente_com_outro_check_nao_usa_o_teto_da_vazia | 25 leituras | passou (só o nome mudou) |

## Sondas (`main` em processo, PR falso, exigido `bateria`)
| Leituras | rc | Total | Saída |
|---|---|---|---|
| 31 parciais + 9 UNKNOWN + MERGEABLE | 0 | 41 | `fim=verde` (antes: 4 na 40.ª) |
| 30 parciais + 9 UNKNOWN + MERGEABLE | 0 | 40 | `fim=verde` |
| 31 parciais + 9 UNKNOWN + 40 parciais | 4 | 80 | incerto, `exigido que faltou: bateria` |
| (39 parciais + 1 UNKNOWN) 9 vezes + 40 parciais | 4 | 400 | incerto, `exigido que faltou: bateria` |
| 10 UNKNOWN | 2 | 10 | `fim=erro: mergeable UNKNOWN ...` |
| 719 presas + 1 UNKNOWN + verde | 4 | 720 | `fim=incerto: 720 leituras sem terminar` |
| 719 presas + verde | 0 | 720 | `fim=verde` |
| 720 presas | 4 | 720 | incerto, com o em andamento e o que faltou |

O UNKNOWN zera a conta da parcial, no máximo 9 vezes; o teto total de 720 não zera.

## Texto
A frase do verde confere entre o código, a docstring, o fragmento do changelog e `skills/esperar-estado/envio-longo.md`; a lista `Saída:` do guia agora traz o `fim=incerto` (4).

## Evidência
- `python3 -m unittest tests.test_vigiar_ci tests.test_vigiar_ci_manifesto`: Ran 75 tests in 106.609s, OK. Carga no início (`/proc/loadavg`): 7.71 9.91 11.93.
- Vermelho (`forge-testes --vermelho e6e6d153d884625f748fc208ee49c9e5774e1edf --modulos test_vigiar_ci`):
  - `vermelho: base=e6e6d153d884 head=80c2261e2fd2 módulos=test_vigiar_ci (restrito por --modulos)`
  - `revertidos à base:` `bin/forge-vigiar-ci`, o fragmento, o guia e os arquivos que vieram da develop (lista abreviada aqui)
  - `Incerto.test_exigidos_desconhecidos_nunca_dao_verde · H=ok · B=falha · prova (asserção)`
  - `Incerto.test_verde_com_mergeable_unknown_nao_conta_como_exigido_ausente · H=ok · B=falha · prova (asserção)`
  - `VigiarCi.test_protecao_sem_permissao_avisa_e_segue · H=ok · B=falha · prova (asserção)`
  - `contagem: não prova (passa na base)=64; prova (asserção)=3`
- Mutação (CI): 31 linhas `morreu` (8, 8, 8 e 7) nas 3 specs do pedido e em `tests/mutantes/v052-vigia-rollup-vazio.json`, nenhum sobrevivente, `rev=8d65f6803551adc41432166673b46baf061a3cd5` sobre `base=e83d54cd57abccd1eb4a476bf0047c33490b4e6e`. A guarda nova (`bin/forge-vigiar-ci:367`) e a do verde (`:356` e `:358`) têm mutante que morreu.
- `bin/forge-mutante --cobertura --base e6e6d153d884625f748fc208ee49c9e5774e1edf`, rc=0: as linhas de condição mudadas saem `coberta`.
