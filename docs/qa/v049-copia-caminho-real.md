---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-caminho-real
commit: 101f5f700028c8477426fc603b619ac599f29468
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (PR 1168, forge-copia no caminho pedido e limpar do clone em --detach)

1.ª rodada no head 101f5f70 (E1.111), diff `37d3e976..101f5f70` (bin/forge-copia, tests/test_forge_copia.py, 2 specs novas, M7 da v0479-limpeza-fim-item, fragmento changelog.d). Este parecer é do domínio do QA; o bloqueante da segurança (A1, commit local só no reflog apagado com o clone em --detach, `docs/security/v049-copia-caminho-real.md`) não é repetido aqui e continua valendo para o merge.

- ci: 101f5f700028c8477426fc603b619ac599f29468 verde

## Achados
- A1 (recomendado) bin/forge-copia:306 · clone em --detach com arquivo ignorado (.git/info/exclude ou .gitignore, ex.: .env.local) passa em `status --porcelain` e é apagado com o arquivo; sonda: rc=0, pasta sumiu. Vale também para clone de branch (herdado); cartão depois do merge

## Critério → teste → resultado
| Critério (cartão FORGE-COPIA-CAMINHO-REAL) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| clone fica no caminho pedido (conferido pelo real) | mutante M7 (bin/forge-copia:418) + teste do caminho | caminho com atalho simbólico | passou |
| limpar acha o clone pelos dois caminhos | testes de `Limpar` do diff | n/a | passou |
| --detach do fechamento apagado sem ler o gh | `test_clone_em_detach_do_fechamento_e_apagado_sem_ler_o_gh` (M5, M6) | PR mesclado não vale (M1) | passou |
| worktree em --detach fica | `test_worktree_em_detach_fica` (M2) | worktree | passou |
| origin de outro repositório fica | `test_clone_em_detach_de_outro_repositorio_fica` (M3) | origin diferente | passou |
| HEAD fora da base fica | `test_head_solto_fica` (M4) | HEAD fora da base | passou |
| nunca com trabalho não enviado | testes de sujeira existentes; sonda do reflog | commit só no reflog | falha, bloqueante A1 da segurança |

`Limpar.test_head_solto_fica`: valor esperado trocado de "não está numa branch" para "não está em origin/develop", com setup que põe o HEAD fora da base; coerente com a regra nova (o caso antigo, solto na base e limpo, agora é apagado de propósito e tem teste próprio). Conferido, não afrouxa.

## Provas
- Testes afetados: `PYTHONPATH=tests python3 -m unittest test_forge_copia` · `Ran 117 tests in 27.361s · OK`.
- Mutantes (um processo, carga abaixo de 8):
  - `v049-copia-caminho-real.json`: M1 a M8 morreram (linhas 307, 319, 322, 324, 340, 347, 418, 341).
  - `v049-copia-caminho-real-2.json`: M9 morreu (linha 362).
  - `v0479-limpeza-fim-item.json` (M7 realinhado): M1 a M8 morreram.
  - Nenhum sobrevivente. Cada linha de guarda mudada no diff (307, 319, 322, 324, 339-341, 418) tem mutante.
- Vermelho antes do verde: não rodado (`forge-testes --vermelho` é pesado; ordem do dono de não rodar a suíte); os 9 mortos provam que cada teste novo cai sem a linha que guarda.
- Sondas: clone `--d2`, arquivo ignorado, `limpar --base origin/develop` -> rc=0, apagado (A1 acima).
