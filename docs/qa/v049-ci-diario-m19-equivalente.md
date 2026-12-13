---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-m19-equivalente
commit: fb8ceb015e982a7f6dd029f207b571cb0329f61f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 M19 de v0481-pedido-arquiva-3 declarado equivalente (PR 1396, E1.1514)

- ci: fb8ceb015e982a7f6dd029f207b571cb0329f61f verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o M19 equivale ao original (conjunto de `etapas_fechadas` igual) | leitura de `bin/forge-check:9372-9445` | `historico` só muda o `estado` de etapa já em `pela_linha` | passou |
| CA-2: a spec segue válida e o teste declarado continua | `de` único em `bin/forge-check` (1 ocorrência), `equivalente` com 20+ caracteres, `testes` mantido, 8 mutantes | justificativa mínima da spec | passou |
| CA-3: nada mais mudou | `git diff 34899e71..fb8ceb01`: só a spec (+1 linha) e o fragmento `changelog.d/` | n/a | passou |

## Equivalência por leitura (R-QA: não esconde teste fraco)
- Única diferença da troca: `etapas_do_proximo(texto, historico, …)` calcula `entregues` e `em curso` a partir do `historico`; com `[]` tudo cai em `não verificável`, salvo as `conferidas`, que não dependem do parâmetro.
- `entregues = {etapa_entregue_na_linha(l) for l in historico}` é o mesmo conjunto que `etapas_fechadas` junta em `pela_linha` (`bin/forge-check:9444`). Toda etapa que o `historico` marcaria `entregue` já entra no resultado por `e in pela_linha`.
- `em curso` e `não verificável` ficam ambos fora de `FECHADAS`; `com_branch_mesclada` só olha `estado != "entregue"` e troca os dois por `FEITA` do mesmo jeito. O conjunto devolvido é igual para qualquer `historico`.
- O teste declarado (`ArquivaSozinho.test_linha_que_cita_outra_etapa_so_fecha_a_atribuida`, linha 232) existe e continua na spec; o que ele guarda (A1: menção em outra linha não fecha) vive em `etapa_entregue_na_linha`, não neste parâmetro. Não é teste fraco: o mutante é inobservável pela saída.
- Sem suíte nem mutação, como o brief pede; a prova é a leitura.

## Provas
- `gh pr checks 1396` no head: todos `pass` (bateria passos, pareceres, python 3.14, suíte python 3.12 partes 1 a 10, instalação, catraca, teto de pulados, árvore provada); `bateria (espera parecer)` pendente por falta deste parecer, o esperado.
