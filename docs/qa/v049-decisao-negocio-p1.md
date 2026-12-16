---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: 4047cc50992b4c774d8a525860e8b546b2ecadd6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 decisão de negócio, passo 1 (E1.2509)

- ci: 4047cc50992b4c774d8a525860e8b546b2ecadd6 verde
`gh pr checks 1560`: todos os checks do head concluídos e verdes (suíte 1 a 10, pareceres, passos, instalação, mutação, teto de pulados, catraca); só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A skill traz as 4 perguntas (a a d) e as frases de efeito (sim/dúvida vira `(negocio)`, vai ao dono, "decisão do time" é erro) | `test_a_skill_traz_as_quatro_perguntas_no_achado_vira_cartao` | cada pergunta: tirar uma derruba | passou; cai sem (a), (b), (c) e (d), uma a uma |
| Os 4 agentes de parecer respondem ao teste por achado | `test_cada_agente_de_parecer_responde_ao_teste_por_achado` | cada agente: tirar a frase de um derruba | passou; cai sem a frase em cada um dos 4 |
| Jarvis espera a `DECISÃO DO DONO` e lê o teste na skill | `test_o_jarvis_espera_o_dono_e_le_o_teste_na_skill` | n/a | passou |

## Provas
Mutação manual, cópia descartável de `git archive HEAD`, `python3 -m unittest tests.test_teste_de_negocio`: trocar cada uma das 4 perguntas por `XX` em `skills/kanban-scrum/SKILL.md` dá `FAILED (failures=1)` no subTest da pergunta; trocar `teste de negócio (kanban-scrum) por achado` em cada um dos 4 agentes dá `FAILED` no subTest do agente. Sem alteração: `OK`, 3 testes.

Vermelho antes do verde (`bin/forge-testes --vermelho 327441778853 --modulos test_teste_de_negocio`):
```
vermelho: base=327441778853 head=4047cc50992b módulos=test_teste_de_negocio (restrito por --modulos)
revertidos à base: agents/jarvis.md, agents/qa-engineer.md, agents/security-engineer.md, agents/tech-lead.md, agents/ux-designer.md, changelog.d/v049-decisao-negocio-p1.md, skills/kanban-scrum/SKILL.md, skills/kanban-scrum/movimento.md
mantidos no HEAD: tests/test_teste_de_negocio.py
... test_a_skill_traz_as_quatro_perguntas_no_achado_vira_cartao · H=ok · B=falha · prova (asserção)
... test_cada_agente_de_parecer_responde_ao_teste_por_achado · H=ok · B=falha · prova (asserção)
... test_o_jarvis_espera_o_dono_e_le_o_teste_na_skill · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=3
```

Frases presas: o diff da base (327441778853) ao head só enxuga texto (nenhuma regra com ID, nenhuma `DECISÃO DO DONO`, nenhuma proibição removida; skip, `(negocio)`, `R-DECISAO`, `R-REVIEW` e `R-QA` seguem nos agentes). Conferi os `invariantes` de `tests/config.json` dos 7 arquivos tocados (jarvis 56, qa 9, segurança 15, tech-lead 30, ux 2, kanban-scrum SKILL 7, movimento 0): cada regex bate no HEAD como batia na base, sem diferença. Os demais testes que leem esses textos rodaram na suíte do CI do head (verde).
