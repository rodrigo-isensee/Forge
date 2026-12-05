---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 4e16966c58564835dda92e4f0c2cb94349166af1
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-entrega-escopo-lote (PR 1204, E1.350, rodada 3)

- ci: 4e16966c58564835dda92e4f0c2cb94349166af1 verde via 13cff1db7e51459ebcc5a9e4a07ff7cbb6d292bc

O CI do `13cff1db` (descendente do `4e16966c`, só com o parecer de segurança por cima) está verde; o run 47481501370, no head atual `57a5c9d5`, concluiu `success` e o `gh pr checks 1204` mostra tudo verde. Código e testes são os do `4e16966c`.

Escopo: só o delta `07966167..4e16966c` (`bin/forge-check`, a spec `-3` e `tests/test_conferencia_dois_pedidos.py`), no clone da branch (head remoto `57a5c9d5`, que só soma pareceres). Suíte inteira não rodada aqui (ordem do dono); só os testes afetados, `FORGE_SUITE_PROCS=1`.

## A4 da segurança (volta 1): fechado
`anexo_do_brief_do_portao` devolve `None` para nome sob `docs/qa/bugs/` (`bin/forge-check:3839`): o registro de bug do QA nunca é anexo do portão e segue só pela E62.1, com o parecer conferido.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Bug do QA no `arquivos:` do brief de QA, gravado com o parecer, segue fora (S5, A4) | `AnexoDoBriefDoPortao.test_bug_do_qa_declarado_pelo_portao_segue_fora` | pasta `docs/qa/bugs/` declarada | passou; falha no 07966167 |
| Controle: `arquivos:` só com o parecer, bug segue fora (S6) | `...test_bug_do_qa_fora_do_arquivos_segue_fora` | bug não declarado | passou nos dois lados (controle, não prova) |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 07966167 --modulos test_conferencia_dois_pedidos`: `contagem: não prova (passa na base)=108; prova (asserção)=1`; o que prova é S5. Conferência à mão, só `bin/forge-check` trocado pelo do 07966167 na cópia e depois restaurado:
- head: `Ran 2 tests ... OK`
- base 07966167: `FAIL: test_bug_do_qa_declarado_pelo_portao_segue_fora`, `Ran 2 tests ... FAILED (failures=1)`; S6 passa (é o controle).

Nota: o brief previa S5 e S6 falhando antes; só S5 falha, S6 é controle que já passava, como a docstring dele diz. Sem efeito no veredito.

## Mutante (um por vez, `FORGE_SUITE_PROCS=1`, `--base 07966167`)
- `bin/forge-mutante tests/mutantes/v049-entrega-escopo-lote-3.json --base 07966167 --ids EA-M15`: `base=079661671765a30ca9245d3df1cfb658b7786c34 mb=079661671765a30ca9245d3df1cfb658b7786c34 rev=57a5c9d532dc3142747dee2e4b3a90f532b59183`; `EA-M15 · morreu · bin/forge-check:3839`.
- `bin/forge-mutante --cobertura --base 07966167`: `coberta · bin/forge-check:3839 · tests/mutantes/v049-entrega-escopo-lote-3.json:EA-M15`; nenhuma linha de guarda do delta sem mutante.

## Parecer
Aprovado no delta: a guarda do A4 está provada por S5 (vermelho na base, verde no head), EA-M15 morreu, a linha mudada tem mutante declarado e o CI do head está verde.
