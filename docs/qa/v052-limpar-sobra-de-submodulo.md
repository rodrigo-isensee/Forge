---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-sobra-de-submodulo
commit: 15f7b60cfae57234cbf7cc1447f6af242ca8826e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, a limpeza segura a cópia que guarda sobra de submódulo (E900.275, PR 1774)

Aprovado. Afrouxamento real: não. A mudança acrescenta um motivo para a cópia ficar. O `status` fora da sombra deixa de olhar o conteúdo de dentro do submódulo, e a cópia com gitlink no índice segue recusada logo depois. As duas specs antigas só mudaram o trecho de origem do mutante, e os jobs de mutação delas passaram.

- ci: 15f7b60cfae57234cbf7cc1447f6af242ca8826e verde

## Achados
- A1 (recomendado) bin/forge-copia:1211 · a mensagem diz o que conferir, mas não como: quando a branch deixou o submódulo sem `deinit`, `git --git-dir=<pasta> stash list` falha com "cannot chdir" (reproduzido). A cópia fica; só o passo seguinte do usuário é que não está dito.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia com sobra fica no `limpar` e no `varrer` (clone e worktree) | `SobraDeSubmodulo` r1, r5, r10; `Entregues.test_sobra_de_submodulo_entregue_fica`; sondas com `limpar --seco` e `varrer --enviadas` | pasta não vazia ou link | passou |
| A mensagem diz o que conferir e como seguir | asserções em `ficam`; sonda de uso | n/a | passou, com A1 |
| Sem submódulo e com a pasta vazia segue saindo | `test_r8_r9_pasta_vazia_ou_ausente_sai`; sondas com `varrer --apagar` e `--enviadas --apagar` | vazia e ausente | passou |
| Pasta ilegível ou pasta do git desconhecida: fica | `test_pasta_ilegivel_fica`, `test_git_que_nao_diz_a_pasta_dele_fica` | erro de leitura (simulado) | passou |
| A conferência de mudança não entra no submódulo | `test_o1_a_conferencia_nao_entra_no_submodulo` | gitlink no índice | passou |
| O fragmento do changelog diz só o entregue | leitura de `changelog.d/v052-limpar-sobra-de-submodulo.md` contra o diff | n/a | passou |

## Cenários e resultado real
Sondas em repositório descartável, pela base de teste do módulo, fora da árvore da cópia:

- Cópia com sobra, clone e worktree: `limpar --seco`, `limpar` e `varrer --seco` saem com o caminho da pasta, o que conferir e "apague à mão". Depois do `deinit`, `log --all` e `stash list` com `--git-dir` mostram o commit e o stash.
- Branch que deixou o submódulo sem `deinit`: a cópia fica; os dois comandos acima saem com código 128 (A1).
- Sem submódulo (worktree) e com `modules` vazia (clone): `varrer --apagar` apagou 2 de 2.
- `varrer --enviadas --apagar`: a cópia com sobra ficou; a de pasta vazia e a worktree sem submódulo saíram.

## Vermelho antes do verde
`bin/forge-testes --vermelho e79e0c23af716ad157ead53ebe6d71e070d24712 --modulos test_forge_copia_varrer`, saída 0. A linha de abertura ficou fora do trecho capturado; o head da cópia era `69d42620a` (código de `15f7b60cf` mais um parecer).

```
Entregues.test_sobra_de_submodulo_entregue_fica · H=ok · B=falha · prova (asserção)
SobraDeSubmodulo.test_git_que_nao_diz_a_pasta_dele_fica · H=ok · B=falha · prova (asserção)
SobraDeSubmodulo.test_o1_a_conferencia_nao_entra_no_submodulo · H=ok · B=falha · prova (asserção)
SobraDeSubmodulo.test_pasta_ilegivel_fica · H=ok · B=falha · prova (asserção)
SobraDeSubmodulo.test_r10_pasta_que_e_link_fica · H=ok · B=falha · prova (asserção)
SobraDeSubmodulo.test_r1_commit_local_na_sobra_fica · H=ok · B=falha · prova (asserção)
SobraDeSubmodulo.test_r5_stash_na_sobra_fica · H=ok · B=falha · prova (asserção)
SobraDeSubmodulo.test_r8_r9_pasta_vazia_ou_ausente_sai · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=108; prova (asserção)=7
```

O teste da pasta vazia passa na base por guardar o que já saía.

## Mutantes
Não rodados aqui, por ordem (máquina carregada). No CI do head `15f7b60cf` (run 51830811259), os três jobs `mutação (specs do diff)` passaram: a spec do pedido (9 mutantes) e as duas reancoradas. A suíte inteira também passou nesse run. `bin/forge-mutante --cobertura --base e79e0c23a`: as condições mudadas saem cobertas, sem linha descoberta.

## Acessibilidade
n/a: ferramenta de linha de comando.
