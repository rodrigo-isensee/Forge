---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-spec-dividida
commit: a681fdc08f119ec50cc493b2a625cc0bd1e6eae1
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: spec de mutantes dividida do pedido (E14.77, PR 981)

- ci: a681fdc08f119ec50cc493b2a625cc0bd1e6eae1 verde

Escopo: `bin/forge-mutante` passa a tratar `<pedido>-<n>.json` com `"pedido": "<pedido>-<n>"` como do mesmo pedido de `<pedido>.json`; pedidos de fato diferentes continuam recusados. Sem UX nem contrato de API; obrigação = E14.77.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.77 spec dividida junto da principal | `ValidacaoDaSpec.test_spec_dividida_do_pedido_com_sufixo_no_nome_e_no_pedido_e_do_mesmo_pedido` (x, x-2, x-3 sem erro) | caminho com diretório (basename) | passou |
| E14.77 pedido diferente segue recusado | mesmo teste: nomes `x.json`, `x-3.json`, `y-2.json`, `x-2.txt` com pedido `x-2`; pedido `y-2` em `x-2.json` | sufixo só no pedido, só no nome, divergente, extensão errada | passou |
| E14.77 sufixo é número | mesmo teste: `x-a` em `x-a.json` recusado | sufixo não numérico | passou |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 8c29c29930bd5f33f9d9435793366de8cfdac058 --modulos test_forge_mutante`, rc=0): `vermelho: base=8c29c29930bd head=a681fdc08f11 módulos=test_forge_mutante`; `contagem: não prova (passa na base)=159; prova (asserção)=1`. O teste novo falha na base e passa no head.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-mutante-spec-dividida.json`, rc=0):
  - M1 · morreu · bin/forge-mutante:471
  - M2 · morreu · bin/forge-mutante:471
  - M3 · morreu · bin/forge-mutante:487
  - M4 · morreu · bin/forge-mutante:464
- `bin/forge-mutante --cobertura --base 8c29c29930bd5f33f9d9435793366de8cfdac058`: `coberta · bin/forge-mutante:471 · tests/mutantes/v048-mutante-spec-dividida.json:M1 · declarado, não provado`; nenhuma condição mudada sem mutante.
- Leitura do diff: a guarda de igualdade com `fullmatch` impede que `x-2` declarado em `x.json` vire do pedido `x`; o grupo guloso trata `x-2-3.json` como base `x-2`, coerente com o nome.
- CI do head: `gh pr checks 981` verde (suíte 1 a 5, instalação 3.14, bateria passos/pareceres/3.14/longas, árvore provada), fora `bateria` e `catraca` que esperam parecer.
