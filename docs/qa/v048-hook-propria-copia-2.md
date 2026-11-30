---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hook-propria-copia-2
commit: c817c683a5283956bc226dbead74a593714c79a6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 (E14.732, guia do conformidade, PR 1053)

- ci: c817c683a5283956bc226dbead74a593714c79a6 verde

Leitura do `gh pr checks 1053`: tudo `pass` ou `skipping` no head, fora `catraca` e `catraca (conferência)` (esperam parecer; PARECER-LE-O-CI); suíte 3.12 partes 1 a 5, instalação 3.14 e `espera em andamento` verdes. Mudança só de texto (`docs/hooks.md` linha 71 e o fragmento do changelog); sem código, sem teste novo, sem vermelho nem mutante a rodar.

## Escopo
Obrigação: o texto da guarda HOOK-PROPRIA-COPIA bate com `hooks/conformidade.py` (`principal`, `fora_da_propria_copia`, `identificar_sessao`) e fecha os achados das três revisões do PR 1044.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ferramentas e identidade: Write, Edit, MultiEdit, NotebookEdit com `agent_id` | leitura de `FERRAMENTAS_DE_ARQUIVO` (conformidade.py:57) e `principal` | sessão principal fora | confere |
| Só com a pasta corrente fora de projeto (A2 da segurança) | `identificar_sessao` (`externo is False`) e `na_sessao_do_forge` | pasta num projeto | confere |
| Cópia de `~/.forge-contrib/wt/` ou `.forge/wt/` com `.git`; nome sem `-<papel>` (com `-2`, `-3`) recusa; `<branch>-c2` recusa o dono | regex de `fora_da_propria_copia`; fixtures `propria-copia-alheia-*`, `-papel-no-meio-`, `-propria-numerada-`, `-papel-vazio-` | sufixo, papel no meio, vazio | confere |
| Sob a raiz só a cópia própria libera; `<raiz>/.forge/wt/` sem `.git` e `.forge/run/` recusam (A1 do QA, A2 do review) | `topo` em `fora_da_propria_copia`; `propria-copia-raiz-*` | saída sem `.git` sob a raiz | confere |
| Fora da raiz e de cópia a guarda não age (saída sem `.git`, docs de controle, `$TMPDIR`) | `propria-copia-saida-sem-git-libera`, `-fora-libera` | fora da raiz | confere |
| Limite do Bash: grava na raiz e na cópia alheia (A1 da segurança) | guarda só no ramo `FERRAMENTAS_DE_ARQUIVO`; Bash segue para `prova_fora_de_projeto` | Bash do subagente | confere |
| Referência ao `docs/security/hook-propria-copia-sandbox.md` ausente (A1 do review) | `grep` no texto novo | referência solta | removida |
| Fixtures `propria-copia-*` | 14 arquivos em `tests/hooks/conformidade/` | n/a | existem |

## Bordas conferidas
- `agent_type` ausente vira o papel `None` no código (comentário em `fora_da_propria_copia`); o guia não o cita, sem efeito prático: `forge-copia` não dá nome com `-None`.
- O guia diz que o `forge-copia clone --papel` "dá" o sufixo; o código sugere o nome (`nome_unico`) e o destino segue o que o autor passa. Redação aceitável, sem achado.

## Resultado da execução
Aprovado. Nenhum achado.
