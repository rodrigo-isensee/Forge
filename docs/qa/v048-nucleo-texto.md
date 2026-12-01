---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-nucleo-texto
commit: 918027d2e6ac3fae28ed53921961ec2eb127f2a6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 nucleo-texto (E14.833, PR 1074)

- ci: 918027d2e6ac3fae28ed53921961ec2eb127f2a6 verde

Mudança só de texto: R-REVIEW (aprovado segue sozinho; recomendado vira cartão nas ideias, fora do pedido do dono), jarvis, tech-lead, qa-engineer, trabalho-em-paralelo, invariantes em `tests/config.json`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| R-REVIEW: aprovado segue sozinho e cartão vai às ideias | `AprovadoSegueRecomendadoSeparado.test_a_regra_traz_o_aprovado_sozinho_e_o_recomendado_nas_ideias` + invariantes (2 trechos novos, nenhum sai) | frase exata na linha certa | passou; vermelho na base |
| tech-lead e QA mandam o recomendado às ideias | `test_o_tech_lead_e_o_qa_mandam_o_recomendado_as_ideias` | os dois agentes | passou; vermelho na base |
| Jarvis, tech-lead e skill deixam o aprovado seguir | `test_quem_integra_deixa_o_aprovado_seguir_sozinho` | 3 fontes | passou; vermelho na base |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho e83f64032cd9 --modulos test_achado_teto_doc`): os 3 testes novos `H=ok · B=falha · prova (asserção)`; os 12 antigos `não prova (passa na base)`, esperado (não são novos).
- Mutantes (`bin/forge-mutante tests/mutantes/v048-nucleo-texto.json`): M1 a M7 `morreu`, zero sobrevivente. As 7 trocas cobrem os 7 trechos novos do diff; sem condição Python mudada (`--cobertura` sem lista).
- CI do head (`gh pr checks 1074`): suíte 1/5 a 5/5, passos, catraca, instalação, python 3.14, verificações longas, pareceres: pass. Só `bateria (espera parecer)` pendente, esperado até os pareceres.
- Sem teste de UI/acessibilidade: não há interface.
