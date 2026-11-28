---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-validar-yaml-workflow
commit: 8bf54d3793253f733dcac2c1cfe236db9a95c01d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: validador de YAML dos workflows (E13.6, revisão E13.18; delta da volta 3, E13.60)

- ci: 8bf54d3793253f733dcac2c1cfe236db9a95c01d verde via 9d2c3e52217474cb0233106830339b96e482668d (diff dele só em docs/reviews/; `gh pr checks`: tudo pass fora `bateria (pareceres)`, `bateria` e `catraca`)

## Revalidação dos meus achados
- A1 (Q10, `continue` por `break` na linha sem par): fechado; sob o mutante, 2 testes falham (asserção).
- A2 (M2, M10, M11 morriam por erro): fechado; `forge-mutante` da spec principal, rev 8bf54d379325: M1 a M10, M12, M13 e M15 a M18 `morreu`, nenhuma linha `(erro)`; M11 e M14 saíram da spec.
- A3 (vermelho sem veredito): fechado; carga em `setUpModule`. `bin/forge-testes --vermelho a19718532c83 --modulos test_validar_yaml_workflow` sai 0: `base=a19718532c83 head=8bf54d379325`, os 21 testes `H=ok · B=erro · prova (API ausente)`.

## Delta 418faf58..8bf54d37
| Mudança | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| laço dos itens por índice, linear (S4) | test_itens_repetidos_em_linha_longa_sao_lineares (64k, 128k, 256k repetições, teto 0,5 s) | máximo (256 mil itens) | passou; spec -b M4 (`resto = resto[i:]` dentro do laço) morre |
| `.github` ou `.github/workflows` como symlink: rc 2, sem ecoar | test_pasta_de_workflows_ou_github_como_link_sai_2 | symlink nas duas pastas; conteúdo do alvo fora do repo não vaza | passou; spec -b M3 (`if False:`) morre |
| subprocessos com `-I` e env mínimo | `_rodar` usado em todos os testes de CLI | n/a | passou |
| módulo carregado em `setUpModule` | vermelho acima | base sem o script | passou |
| chave sem valor (`or ""`) | test_workflow_bom_passa; spec -b M1 `or "x:"` | valor vazio | morre por asserção |

## Cenários e resultado real
- Local: `python3 -m unittest tests.test_validar_yaml_workflow` = 21 testes OK.
- Mutantes, uma chamada por spec (as duas juntas, o `forge-mutante` recusa: pedidos diferentes): `v048-validar-yaml-workflow.json` rev 8bf54d379325, 16 mutantes, todos `morreu`, rc 0; `v048-validar-yaml-workflow-b.json` rev 8bf54d379325, M1 a M4 (os M19 e M20 do brief) `morreu`, rc 0. Nenhum por erro.
- Mutante meu, `continue` por `break` na linha 50: 2 testes falham.
- A spec -b termina sem quebra de linha final (cosmético, sem efeito).
