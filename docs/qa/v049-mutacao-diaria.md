---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-diaria
commit: c0de9dcf25965aaca92600f8ccc7f76364cbd04f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# Parecer de QA: mutação diária sem root (PR 1258, E1.573)

- ci: c0de9dcf25965aaca92600f8ccc7f76364cbd04f verde

Escopo: diff `d2dd4dd2..c0de9dcf` (4 arquivos): `tests/mutantes/lote-s1-scripts.json` (M8 equivalente), `tests/mutantes/prepush-projeto-trava-3.json` (M15 equivalente), `tests/test_prepush_so_docs.py` (M18: pasta `/usr` no lugar de `/`) e o fragmento do changelog. Sem código de produção, sem UI. Nenhum mutante rodado nesta máquina (a mutação é do CI).

## Critério -> teste -> resultado
| Critério (cartão MUTACAO-DIARIA-FALHA-6-RODADAS) | Teste ou conferência | Fronteira protegida | Resultado |
|---|---|---|---|
| M8 e M15 não reprovam mais a diária sem root | spec com `equivalente` (20+ caracteres) e, no M15, sem `testes` | ramo inalcançável sem root | spec válida; M8 mantém `testes` (o forge-mutante o confirma se passar); M15 só declara |
| M18 passa a matar o mutante sem `-O` sem root | `TravaDaChecagem.test_pasta_de_outro_dono_recua_ou_e_recusada` com `/usr` | pasta de outro dono sem escrita alheia | análise estática confere; execução não-root não foi possível aqui (ver Pendência) |
| Linhas de guarda mudadas com mutante | `bin/forge-mutante --cobertura --base d2dd4dd2` | n/a | rc 0; só "spec editada" nas 2 specs, nenhuma condição Python mudada |

## Execução
- CI do head: `gh pr checks 1258` com `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (suíte verde, falta parecer)`, `bateria (verificações longas)`, `catraca`, `catraca (conferência)`, `instalação`, `suíte` 1/10 a 10/10 e `teto de pulados`, todos pass no sha c0de9dcf. Os 5 `skipping` são jobs de push na `develop` (não se aplicam ao PR).
- Afetados locais: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_varredura_divida tests.test_prepush_so_docs`: 86 testes, OK (skipped=9).
- Os 9 pulos vêm do sandbox (`chown` para o uid 65534 falha, EINVAL); pulado vale como não rodado. Entre eles o ramo root do teste de M18 e `test_trava_link_pasta_ou_alheia_recusada` (o que mata o M15 como root).

## Análise do M18 (a troca de `/` por `/usr`)
- `pasta_confere` (`templates/projeto/.githooks/pre-push:189`) exige `-d`, não link, `-O` e sem escrita alheia. Com `XDG_RUNTIME_DIR=/`, `${XDG%/}` vira vazio, `[ -d "" ]` falha e o hook cai no `$HOME` antes de olhar o dono: o mutante sem `-O` sobrevivia.
- Com `/usr` (dono root, 755, não link), sem `-O` a pasta passaria, a trava iria para `/usr/forge-prepush-<uid>.lock`, não gravável por usuário comum, e `exec 9>>` barra (rc diferente de 0): o teste cai, o mutante morre. Com `-O`, recua ao `$HOME`, como o teste espera. O raciocínio é coerente.
- A troca fica fora do ramo root; como root o teste não mudou (passou no ramo não-pulado da classe: 11 testes, OK, skipped=2).

## Vermelho antes do verde
Não executável aqui: o sandbox só mapeia o uid 0 (`setpriv --reuid` falha com EINVAL), então nem a base (`/`) nem o head (`/usr`) rodam como usuário comum. A prova do vermelho é a rodada diária de mutação no CI (M18 morto, M8 e M15 como equivalentes). Não é defeito do diff: é lacuna de prova desta máquina.

## Pendência
A rodada diária de mutação com o head `c0de9dcf` precisa confirmar M18 morto e M8 `equivalente` (o M8 roda o teste de log como usuário comum; se cair, o forge-mutante dá rc 2 de equivalente falso). Quem verifica: a próxima diária ou o `tech-lead` ao mesclar.

## Achados
- A1 (recomendado) tests/mutantes/lote-s1-scripts.json:77 · M8 declarado equivalente mantém `testes`; se a diária cair sob o mutante o forge-mutante dá rc 2. Conferir na primeira diária pós-merge; sem confirmação, vira cartão.
