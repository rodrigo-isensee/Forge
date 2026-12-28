---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promocao-prova-da-rodada
commit: 4411676525d039ea7e730ebfee51d5e895672b5d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1889 (E1.4231, revalidação depois da volta)

Gatilhos: controles do Forge (o leitor dos checks exigidos antes do merge), CI e workflow (leitura das rodadas e dos PRs por API)

afrouxamento real: não. O descarte da superada passou a rodar só entre as rodadas provadas do PR, então o conjunto que decide os exigidos ficou igual ou maior, e o que entra a mais nunca é verde: nada que parava passa a mesclar. O descarte dos demais check-runs é o mesmo de antes. As outras mudanças são texto das paradas e uma parada própria para a leitura do PR que falha, que já parava.

- ci: 4411676525d039ea7e730ebfee51d5e895672b5d verde

## Resultado
Aprovado. Nenhum resultado de fora esconde mais um vermelho exigido, no P6 nem no passo 6, e as paradas sobre a rodada dizem o que fazer.

Delta lido: `forge-check parecer delta`, de `7171db7a` a `44116765` (`bin/forge-fechar` e `tests/test_fechar_checks_do_head.py`).

| Achado anterior | Estado |
|---|---|
| A1 (bloqueante) | resolvido no P6 e no passo 6: `bin/forge-fechar:1531-1534` filtra pelas suítes provadas e só depois descarta a superada |
| A2 (recomendado) | aberto, sem mudança; registrado como ideia |

## Sondas repetidas (`gh` falso dos testes, sem rede)
Em todas há um verde velho do PR (id 11). O de fora vem de suíte sem rodada do PR.

| Entrada | P6 | Passo 6 |
|---|---|---|
| S1: failure do PR (id 20), verde de fora (id 30), push da marca cancelado | para, 0 merge (antes: mesclava) | para, 0 merge |
| S2: cancelled do PR (id 20), verde de fora (id 30) | para, 0 merge (antes: mesclava) | para, 0 merge |
| As mesmas duas com o de fora em skipped; e timed_out na catraca com verde de fora | para, 0 merge | para, 0 merge |
| Legítimo: failure de fora mais velho que o verde do PR | mescla | mescla |

O push cancelado só existe na promoção; no passo 6, a S1 roda sem ele. Os testes novos fixam a S1 e a S2 no P6 (`test_verde_de_fora_nao_esconde_o_vermelho_do_pr`) e a S2 no passo 6 (`test_verde_de_fora_nao_tira_da_conta_o_cancelado_do_pr`), e um mutante que volta a ordem está em `tests/mutantes/v049-fechar-p6-prova.json`.

## Achados
- A2 (recomendado) bin/forge-fechar:1519 · não explorável: a base da rodada é a atual do PR, não a de quando ela rodou. Lido no código, sem prova na plataforma. Sem mudança desde a rodada anterior; já registrado como ideia. Dono: tech-lead.

## Sondas

## O que o corpo do PR declara que resta: checks não obrigatórios
Confirmado e não explorável com os workflows de hoje. Não é achado: o comportamento é anterior ao PR e fica fora do diff.
- Reproduzido: um check não obrigatório em failure na rodada do PR, com um verde de fora mais novo do mesmo nome, mescla no P6 e no passo 6. Sem o verde de fora, para. A causa é a leitura da execução mais recente de cada nome, de qualquer rodada (`bin/forge-fechar:1552`).
- Por que não dá ganho: na rodada do PR, o vermelho de um job que prova algo chega a um check obrigatório, e esse já é filtrado pela rodada. O agregador `bateria` depende dos passos, dos pareceres, das verificações, da suíte, dos pulados e da mutação (`.github/workflows/ci.yml:897`); `bateria (python 3.14)`, da instalação (`:473`); `catraca`, da conferência (`.github/workflows/catraca.yml:119`). Os três rodam mesmo com a dependência vermelha e reprovam. Com o agregador do PR vermelho, a sonda para nos dois passos.
- Fora disso sobra o job que cancela rodadas obsoletas, que não prova nada sobre o código. Um check que o ruleset do destino exigir entra nos obrigatórios e recebe o filtro.
- Quando muda: se nascer um job de PR que prove algo e fique fora desses agregadores e do ruleset. Aí o verde de fora pediria só escrita no repositório para disparar outra rodada.

## Texto das paradas
Lido como controle, porque quem para segue o que está escrito. Nenhuma mensagem sugere contornar a prova: com dois PRs no commit, pede outro commit; com o PR fechado, manda reabrir antes de repetir; com vermelho, manda consertar a causa. Reabrir ou repetir o comando passa de novo por toda a conferência. A releitura do estado para escolher a mensagem roda em subshell e, se falha, cai no texto geral, sem mudar o veredito.

## Riscos aceitos e ferramentas
Nenhum risco aceito pelo usuário foi pedido nem usado. A janela entre a releitura do PR e o merge segue como na rodada anterior, sem achado.
- CI do head `44116765`, por `gh pr checks 1889`: tudo concluído e verde, com a suíte, a instalação e a mutação das duas specs; só `bateria (espera parecer)` está pendente.
- Rodei localmente só `tests/test_fechar_checks_do_head.py` (42 testes, OK) e as sondas acima.
- Não verificado: nenhuma promoção real rodou com este código, e o filtro não foi provado contra um PR de promoção aberto.
- Faltam no PATH, e não instalei: `gitleaks`, `actionlint` e `zizmor` (lacuna já registrada na rodada anterior). O diff não toca workflow nem segredo.
