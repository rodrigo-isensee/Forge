---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fila-forge-check
commit: e5433f8f5cf4731c1aa88973e57febb10498c60d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048-fila-forge-check (PR 1153, E14.1532)

Escopo: diff `8adc3059..e5433f8f` (FORGE-CHECK-GIT-EM-LOTE): `trabalho_da_branch` no `bin/forge-check`, que troca 3 a 4 processos do git por linha do `## Histórico` por um `rev-list <head> --not <base>`, em `desde_valido` e `base_sha_como_desde`. Pergunta: a leitura em lote devolve o mesmo que a uma a uma?

- ci: e5433f8f5cf4731c1aa88973e57febb10498c60d verde

CI lido por `gh api .../commits/e5433f8f.../check-runs` (o head atual da branch, 6312f087, só soma os pareceres de review e segurança e tem o run em andamento): `bateria` (python 3.14), as 10 partes da suíte, teto de pulados, passos, pareceres, instalação, verificações longas e árvore já provada: todos `success`. A suíte inteira não foi rodada aqui.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesma escolha do Desde (última linha ancestral do head e fora da base) | `test_a_ultima_linha_da_branch_vale_e_a_da_base_nao` | linha da base, sha inexistente | passou (CI) |
| Custo constante de processos | `test_processos_do_git_nao_crescem_com_as_linhas` | 81 linhas, até 4 e 5 chamadas | passou (CI) |
| Sem linha, sem git | `test_sem_linha_nao_roda_o_git_no_desde_valido` | histórico vazio | passou (CI) |
| Base que não resolve não tira nada | `test_base_ref_que_nao_resolve_nao_tira_nada` | ref inexistente | passou (CI) |
| Base_ref tira o que já entrou | `test_base_ref_tira_o_que_ja_entrou` | base_ref adiante | passou (CI) |
| Head que não resolve: vazio | `test_head_que_nao_resolve_da_vazio` | sha40 inexistente | passou (CI) |
| Git que falha: vazio (falha fechada) | `test_rev_list_que_falha_da_vazio` | rc 128 com saída parcial | passou (CI) |
| Conferida da branch impede o Base-sha como Desde | `test_conferida_da_branch_impede_o_base_sha_como_desde` | conferida da base não conta | passou (CI) |

Equivalência conferida na leitura: o antigo `sha_do_commit(c) == c and e_ancestral(c, head) and not ja_na_base` vira `c in rev-list(head ^base_sha ^base_ref)`; o head entra no conjunto (como o `e_ancestral(c, c)`), o sha abreviado ou inexistente fica fora (como o `sha_do_commit(c) == c`), e a base que não resolve sai do `--not` (como o `e_ancestral` que falha). O `base_ref` e o `base_sha` resolvidos viram sha40 antes de ir ao `rev-list`, sem opção injetável.

## Mutação (bin/forge-mutante, rev 6312f087cf03; código igual ao de e5433f8f, só pareceres a mais)
Carga: a 1ª rodada com a carga abaixo de 8 (após espera de cerca de 4 min); a 2ª esperou de novo e rodou com a carga baixa.
```
forge-mutante: pedido=v048 rev=6312f087cf03 spec=10c3d86fd6e8e91ad78d6902d7dcdc397b714cee7a9bb760c48bc1ebb5dc8b76
GL-M1 · morreu · bin/forge-check:2954 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
GL-M2 · morreu · bin/forge-check:2956
GL-M3 · morreu · bin/forge-check:2958
GL-M4 · morreu · bin/forge-check:2968
GL-M5 · morreu · bin/forge-check:2966
GL-M6 · morreu · bin/forge-check:2979
GL-M7 · morreu · bin/forge-check:2977
GL-M8 · morreu · bin/forge-check:2978
rc=0
```
Spec realinhada `v047-conferida-por-branch` (os mutantes que o diff reescreveu), mesma rev:
```
CB-M1 · morreu · bin/forge-check:2946
CB-M2 · morreu · bin/forge-check:2966
CB-M3 · morreu · bin/forge-check:2978
CB-M4 · morreu · bin/forge-check:2999
CB-M5 · morreu · bin/forge-check:3016
CB-M6 · morreu · bin/forge-check:11849
CB-M7 · morreu · bin/forge-check:11851
CB-M8 · morreu · bin/forge-check:2946
rc=0
```
Cobertura da lista contra o diff: cada condição nova (`topo is None`, `if s`, `if cod`, `c in da_branch`, `if bases`, `if conferidas`, filtro `conferida`) tem mutante; a condição removida (`sha_do_commit(c) == c`) vem em `isentas` com motivo. As specs `pn1-desde-base`, `lote-l08-e12` e `t6t3-mensagem` (só realinhadas) não foram rodadas aqui; a suíte do CI verde cobre os testes que elas apontam.

Vermelho antes do verde: não rodei `forge-testes --vermelho` (ordem do dono de não carregar a máquina); o teste novo exercita `trabalho_da_branch`, que não existe na base, então cai na base por `AttributeError`, e os mutantes mortos provam que cada teste falha sem a guarda.
