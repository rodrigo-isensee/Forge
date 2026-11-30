---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hook-propria-copia
commit: 038916f8d736c79a79bfcbdbc58937cd4f2957ff
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 hook-propria-copia (PR 1044, só documentação, E14.683)

- ci: 038916f8d736c79a79bfcbdbc58937cd4f2957ff verde

Escopo: delta ac091284..038916f8 (`docs/hooks.md`, `changelog.d/v048-hook-propria-copia.md`), lido contra `fora_da_propria_copia` em `hooks/conformidade.py:4977` e o gancho em `principal` (linha 4950). Não há parecer anterior deste pedido na branch nem em outra ref (`git log --all -- docs/qa/v048-hook-propria-copia.md` vazio): não há achado anterior a revalidar; esta é a 1ª rodada do QA.

## Achados
- A1 (bloqueante) docs/hooks.md:71 · O texto diz que a pasta de saída de `wt/` sem `.git` e a pasta de controle "seguem com as outras regras", mas o código recusa ("raiz da sessão") tudo sob a raiz fora de cópia com `.git`: `<raiz>/.forge/wt/saida/x` e `<raiz>/.forge/run/x` recusam; só a saída fora da raiz (`~/.forge-contrib/wt/`) libera.
- A2 (recomendado) docs/hooks.md:71 · O guia cita `docs/security/hook-propria-copia-sandbox.md`, que não existe na branch nem na develop (o código e a fixture citam o mesmo caminho); referência solta.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ferramentas: Write, Edit, MultiEdit, NotebookEdit, com `agent_id` | leitura de `FERRAMENTAS_DE_ARQUIVO` (conformidade.py:57) e do gancho (4948-4953); fixtures `propria-copia-alheia-{write,edit,notebook}-bloqueia` | sem `agent_id` (sessão principal) | passou |
| Nome `-<papel>` com `-2`, `-3`; `<branch>-c2` recusa o dono; papel no meio não conta | CT-01 abaixo (`fora_da_propria_copia`) e fixtures `propria-copia-{propria-numerada-libera,papel-no-meio-bloqueia}` | sufixo `-c2` | passou |
| Raiz da sessão fora de cópia recusa; `~`, `..` e links resolvidos | CT-01 e fixtures `propria-copia-{raiz-write,raiz-relativo,ligacao-raiz}-bloqueia` | `../fora` libera | passou |
| Pasta de saída de `wt/` sem `.git`, `$TMPDIR`, scratchpad e pasta de controle seguem com as outras regras | CT-01 e fixtures `propria-copia-{saida-sem-git,fora}-libera` | saída sem `.git` dentro da raiz; `.forge/run` | falhou (A1) |
| Limite do Bash (não é do hook) | leitura: o gancho só vale para `FERRAMENTAS_DE_ARQUIVO` | n/a | passou |
| Fragmento do changelog | leitura; `forge-check docs` | n/a | passou |

## Cenários e resultado real
CT-01, `fora_da_propria_copia` chamada direto com raiz temporária e `agent_type=forge:qa-engineer` (script no scratchpad da sessão):
```
.forge/wt/saida/x raiz da sessão (a cópia principal)
.forge/wt/b-qa-engineer/x None
.forge/wt/b-qa-engineer-2/x None
.forge/run/x raiz da sessão (a cópia principal)
src/x raiz da sessão (a cópia principal)
../fora/x None
c2 cópia de outro agente (b-c2; papel: qa-engineer)
outro papel cópia de outro agente (b-qa-engineer; papel: review)
```
Correção sugerida (autor do texto): dizer que a pasta de saída sem `.git` e o `$TMPDIR` só liberam fora da raiz da sessão, e que a pasta de controle dentro da raiz também recusa (ou ajustar o código, se a intenção for liberar). O diff não muda código: não há linha de guarda mudada, nem teste novo, nem mutante a rodar.

## CI
`gh pr checks 1044` no head 038916f8: bateria, bateria (pareceres, passos, python 3.14, verificações longas), catraca, catraca (conferência), instalação (python 3.14), suíte 3.12 partes 1 a 5, teto de pulados e árvore já provada: todos pass; os skipping são checks de push na develop.
