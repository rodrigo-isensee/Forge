---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-sobra-de-submodulo
commit: 15f7b60cfae57234cbf7cc1447f6af242ca8826e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.274 (PR 1774)

Aprovado, sem achados. A limpeza de cópias passa a segurar a cópia que guarda sobra de submódulo, e a conferência de mudança (`git status`) deixa de entrar no submódulo.

Gatilhos: controle do Forge que decide o que se apaga (`bin/forge-copia`)

- ci: 15f7b60cfae57234cbf7cc1447f6af242ca8826e verde

## Respostas às perguntas
1. **Os casos do estudo estão fechados?** Sim: R1, R2, R5, R10 e O1.

   | Caso | Resultado no head | Prova |
   |---|---|---|
   | R1, commit local na sobra | fica | sonda e `test_r1_commit_local_na_sobra_fica`; no `--entregues`, `test_sobra_de_submodulo_entregue_fica` |
   | R2, sobra sem o `deinit` | fica | sonda |
   | R5, stash na sobra | fica | sonda e `test_r5_stash_na_sobra_fica` |
   | R10, `modules` é link | fica, e o alvo segue intacto | sonda e `test_r10_pasta_que_e_link_fica` |
   | O1, gitlink no índice | fica, e o `status` não entra no submódulo | sonda e `test_o1_a_conferencia_nao_entra_no_submodulo` |

   Também ficam o link quebrado, o `modules` que é arquivo e o submódulo com barra no nome. A pasta vazia ou ausente segue saindo.
2. **Abriu caminho novo de perda ou de execução?** Não. O código novo só lê: um `git rev-parse` com o mesmo prefixo blindado dos outros comandos e a listagem de uma pasta (`bin/forge-copia:1200-1212`). Erro em qualquer um dos dois segura a cópia. Na worktree, a pasta conferida é a dela, não a do principal. A conferência roda de novo antes de apagar e, no `varrer`, também depois da troca de nome.
3. **Alguma recusa saiu?** Não. O `status` fora da sombra deixa de listar a edição dentro do submódulo (`bin/forge-copia:1168`), mas a cópia com gitlink no índice continua recusada logo depois (`bin/forge-copia:1193-1199`). Muda só o motivo impresso. A opção na linha de comando também vale sobre a config `ignore` do submódulo. A ordem entre `status` e índice é a da develop.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Comparado com a develop, há uma recusa a mais e nenhuma a menos. Nas duas specs antigas de mutação, só a âncora `de` acompanha a linha nova; o `para`, a guarda e os testes são os mesmos.

## Provas
- Nove sondas em repositórios temporários, com clone e worktree, no `limpar`, no `varrer --seco` e `--apagar` e no `--enviadas`: 9 de 9 no head. Na base `e79e0c23a`, as mesmas sondas falham em 8; a nona é a do caso legítimo (pasta vazia), que passa nas duas.
- Testes do diff e os vizinhos de submódulo: 15 testes, `OK` na cópia de revisão.
- Suíte e mutação das três specs do diff: checks verdes no CI do commit revisado.

## Limites
A pasta ilegível e a falha do `git rev-parse` são provadas com falha simulada. Submódulo dentro de submódulo não foi medido; pela leitura, a pasta não vazia já segura.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Custo declarado no PR: a sobra sem trabalho próprio também segura a cópia, que sai à mão. Ferramentas: leitura do diff, sondas locais e os testes citados.
