---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: 04a852c3c64e45e2cc669c1675246e2efa32922e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 decisão de negócio, passo 1 (E1.2509, revalidação E1.2519)

- ci: 04a852c3c64e45e2cc669c1675246e2efa32922e verde
`gh pr checks 1560` lido na hora, no head 04a852c3: suíte 1 a 10, pareceres, passos, instalação, python 3.14, verificações longas, mutação (lista das specs e specs do diff), teto de pulados, árvore já provada, catraca (conferência) concluídos e verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

A rodada anterior (aprovada em 4047cc50, tabela critério → teste → resultado) fica no git. Aqui só o delta 956b5a98..04a852c3, que `forge-check parecer delta` lista no domínio do QA: `agents/security-engineer.md`, `skills/kanban-scrum/SKILL.md`, `skills/kanban-scrum/movimento.md`, `tests/test_teste_de_negocio.py`.

## Delta lido
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Achado de segurança com caminho de ataque segue `R-SEGURANCA` e não vira `(negocio)`, nas duas fontes (skill e agente de segurança) | `test_achado_de_seguranca_com_ataque_nao_vira_negocio` | a ressalva em cada fonte: tirar de uma, a outra continua e o teste cai | passou |

Os outros 3 testes do módulo seguem verdes no head (módulo inteiro: `OK`).

## Provas
Vermelho antes do verde (`bin/forge-testes --vermelho 956b5a98 --modulos test_teste_de_negocio`):
```
vermelho: base=956b5a98e824 head=04a852c3c64e módulos=test_teste_de_negocio (restrito por --modulos)
revertidos à base: agents/security-engineer.md, skills/kanban-scrum/SKILL.md, skills/kanban-scrum/movimento.md
mantidos no HEAD: tests/test_teste_de_negocio.py
tests.test_teste_de_negocio.TesteDeNegocio.test_achado_de_seguranca_com_ataque_nao_vira_negocio · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (asserção)=1
```
Os 3 "não prova" são os testes da rodada anterior, que já valem na base do delta; o novo prova.

Mutação manual, cópia descartável, `python3 -I tests/test_teste_de_negocio.py`: sem alteração `OK`; removida a ressalva só de `agents/security-engineer.md` dá `FAILED (failures=1)` em `test_achado_de_seguranca_com_ataque_nao_vira_negocio`; removida só de `skills/kanban-scrum/SKILL.md` dá `FAILED (failures=1)` no mesmo teste. O teste cai sem a ressalva em cada uma das duas fontes.

Frases presas nos cortes compensatórios (descrição do agente, "Você propõe; o dono do artefato implementa", "Seu parecer é sobre o commit final", a frase do histórico de retrabalho em `SKILL.md`): nenhuma aparece em `tests/`, `tests/config.json` nem `docs/regras/` (busca literal vazia). A frase do histórico não saiu: foi movida para `skills/kanban-scrum/movimento.md` e a `SKILL.md` aponta para ele. Os `invariantes` de `tests/config.json` dos arquivos tocados (segurança 15, `SKILL.md` 7; `movimento.md` sem entrada) batem no head: 22 checados, 0 falhas. Sem regra com ID nem `DECISÃO DO DONO` removida no delta; `R-SEGURANCA` entrou, nada saiu.

Sem arquivo de mutantes declarado: o delta é texto e um teste, sem linha de guarda em `bin/`, `hooks/`, `.githooks/` nem `tests/catraca.py`.
