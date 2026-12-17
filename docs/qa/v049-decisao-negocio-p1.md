---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: a60ed224eee73754391f3fbfeae03c19c769c76f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 decisão de negócio, passo 1 (E1.2509, revalidação E1.2534)

- ci: a60ed224eee73754391f3fbfeae03c19c769c76f verde
Run CI 49770596629 do head a60ed224 concluído: suítes 1 a 10 (py 3.12), bateria (passos), verificações longas, python 3.14, instalação, mutação (lista das specs e specs do diff), teto de pulados e árvore já provada na develop, todos `success`; só `bateria` e `bateria (pareceres)` falharam, que esperam parecer (o do QA é este).

A rodada anterior (aprovada em 04a852c3, com a tabela critério → teste → resultado e o vermelho antes do verde) fica no git. Aqui só o delta dd30b37b..a60ed224, que `forge-check parecer delta` lista no domínio do QA: `skills/kanban-scrum/SKILL.md`, uma linha. O commit b2e75b5a (head atual da branch) só acrescenta o parecer de review, fora do domínio.

## Delta lido
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste de negócio (`R-DECISAO`) e ressalva de segurança (`R-SEGURANCA`) seguem na skill: a ressalva só mudou de lugar, para o fim do item | `tests/test_teste_de_negocio.py` (4 testes, incl. `test_achado_de_seguranca_com_ataque_nao_vira_negocio`) | a ressalva presente na skill e no agente de segurança | passou: `Ran 4 tests ... OK` na cópia do head |

Conferido no delta: a frase da ressalva de segurança continua uma vez em `SKILL.md`; a linha mantém a exigência da linha `DECISÃO DO DONO`, a regra do `ERRO-JARVIS:` e o `(negocio)`; nenhuma frase presa saiu. Os `invariantes` de `tests/config.json` de `SKILL.md` e `security-engineer.md`: 22 checados por regex, 0 falhas. Nenhuma regra com ID nem `DECISÃO DO DONO` removida. O teto do jarvis e os testes de texto seguem verdes (suítes do run acima).

Vermelho antes do verde: sem teste novo no delta (só texto), não se aplica. Mutantes: sem linha de guarda em `bin/`, `hooks/`, `.githooks/` nem `tests/catraca.py`, sem arquivo de mutantes.
