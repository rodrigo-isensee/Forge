---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-jarvis-md
commit: 77573c1ce03a0a2916f9330c41fab280e3096f45
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 faixa agents/jarvis.md (E14.365, PR 1010, volta 1, delta até 77573c1c)

- ci: 77573c1ce03a0a2916f9330c41fab280e3096f45 verde

Delta lido: `git diff ddbc0527 77573c1c` (agents/jarvis.md, docs/melhoria/faixa-jarvis-md.md, tests/test_jarvis_nucleo.py). `forge-check parecer delta`: `revalida: sim` (o último parecer reprovou).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Passo 6 diz "o não explorável pelo revisor sem outra volta vira cartão" | `test_jarvis_nucleo.VoltaRetomadaEAceiteEmParalelo.test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona` (assertIn) | texto exato do passo 6 | passou; falha na base (vermelho abaixo) |
| Núcleo do jarvis.md dentro do teto | `test_jarvis_nucleo` (46) e `test_forge.Orcamento` | teto do núcleo | passou |
| A1 da 1ª rodada: doc da faixa não copia texto de regra | `test_forge.AntiDuplicacao` | regra só na fonte | passou (a linha cita só `R-SEGURANCA` e `docs/regras/R-SEGURANCA.md:17`) |
| A2 do review anotado como cartão | leitura de `docs/melhoria/faixa-jarvis-md.md` ("Fora desta faixa") | n/a | cartão SEGURANCA-RECOMENDADO-ALINHAR-FONTES citado, para depois do merge |

## Resultado real
Vermelho, `bin/forge-testes --vermelho ddbc0527 --modulos test_jarvis_nucleo`:
`tests.test_jarvis_nucleo.VoltaRetomadaEAceiteEmParalelo.test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona · H=ok · B=falha · prova (asserção)`
`contagem: não prova (passa na base)=45; prova (asserção)=1`

Local: `python3 -m unittest tests.test_jarvis_nucleo` = 46 OK; `tests.test_forge.AntiDuplicacao tests.test_forge.Orcamento` = 4 OK.

CI do head (run 46257727206, headSha 77573c1c): todos os checks concluídos e verdes (bateria passos, python 3.14, verificações longas, instalação, catraca, suíte 3.12 partes 1 a 5, teto de pulados, árvore já provada); `bateria (pareceres)`, `bateria (espera parecer)` e `catraca` também passam.
