---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-readme-regras-teto
commit: 833ff5656ec28062f211d5e2a49d9d99ee20ec18
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 PR 1105 (texto das regras: tarefas pesadas pela carga e memória) E14.1095

- ci: 833ff5656ec28062f211d5e2a49d9d99ee20ec18 verde

Diff contra a develop: `docs/regras/README.md` (R-WIP: "as tarefas pesadas uma por vez" vira "pela carga e memória"), `tests/config.json` (invariante do mesmo trecho) e o fragmento de changelog. Sem código de produção, sem tela, sem pedido de guarda: não há oráculo, mutante nem acessibilidade a conferir.

## Achados
- A1 (recomendado) docs/regras/R-TETO.md:16 · a fonte de R-TETO ainda diz "tarefas pesadas uma de cada vez"; o índice agora diz "pela carga e memória" (como hooks/pesado.py admite). Alinhar a fonte em PR com a marca de afrouxar; vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Texto do índice de R-WIP segue o `pesado` (carga e memória) | `tests.test_forge.RegrasInviolaveis.test_trechos_obrigatorios` (invariante nova em `tests/config.json`) | trecho exato "as tarefas pesadas pela carga e memória" no README | passou |
| Invariante falha sem a mudança | mesmo teste, README restaurado da develop com o `config.json` do PR | texto antigo reprovado | falhou como esperado (`Regex didn't match ... as tarefas pesadas pela carga e memória`) |
| Orçamento do núcleo segue verde | `python3 -m unittest tests.test_jarvis_nucleo` | tamanho do núcleo do Jarvis | passou (47 testes, OK) |

## Cenários e resultado real
- Vermelho/verde feito à mão numa cópia (a mudança é de texto, a invariante vive no `config.json`): README da develop com o `tests/config.json` do PR dá `FAILED (failures=1)`; com o README do PR dá `OK`. Árvore restaurada, limpa.
- `tests.test_jarvis_nucleo`: `Ran 47 tests ... OK`.
- Suíte inteira: não rerrodada (R-QA); CI do head `833ff5656ec2` com a bateria concluída verde (suíte 1 a 10/10, python 3.14, instalação, verificações longas, pareceres, passos, teto de pulados, árvore já provada); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, como previsto.
- `forge-check proximo --etapa E14.1095` recusou a etapa de 4 dígitos (defeito conhecido).
