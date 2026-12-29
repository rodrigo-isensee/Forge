---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-diff-sem-reler-config
commit: 5c01ebba7acf5275cf435b6d7b1e7695c333c857
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.605 (PR 1928), volta 1

Aprovado, sem achado. O parecer vale para o PR inteiro neste head. O delta lido vai de 281451ee6bdcea4662baedff70463ca174b14846 a 5c01ebba7acf5275cf435b6d7b1e7695c333c857.

Gatilhos: controle do Forge (`bin/forge-check`: classe, gatilhos e validade do parecer).

- ci: 5c01ebba7acf5275cf435b6d7b1e7695c333c857 verde

## Achados

## Sondas

## Achado anterior
A1 (recomendado): corrigido. A exigência de um commit único passou para dentro de `commit_vale`, `linhas_do_diff` e `arquivos_da_entrega`, com teste e mutantes próprios.

## O que foi conferido no delta

| Requisito | Evidência | Resultado |
|---|---|---|
| Só um commit vale como ref | `bin/forge-check:2908`, usada em `:1059`, `:1134` e `:1309` | intervalo, lista de pais, árvore, opção, `--` e nome de arquivo são recusados nas três leituras |
| `mudancas_da_entrega` | `bin/forge-check:1328` a `:1336` | recusa pela lista da entrega, antes da leitura própria |
| Segunda leitura, com várias bases comuns | `bin/forge-check:1136` a `:1139` | recebe a mesma ref já conferida; mesma lista de antes para um commit, e recusa para o resto |
| `ignore` do submódulo | `bin/forge-check:1058`, `:1134`, `:1309`, `:1336` | no `.gitmodules`, na configuração do repositório ou na do usuário, não esconde mais a troca de commit |
| Sem o processo a mais do `sha_do_commit` | `bin/forge-check:2908` | nas formas sondadas, nenhuma dá diferença vazia indevida: ou é recusada, ou resolve para o próprio commit e compara de verdade |
| Refs legítimas | sonda própria | branch, tag anotada, sha inteiro e curto, `HEAD`, pai e reflog dão a resposta da base |
| Texto público | changelog, testes e specs de mutação | descrevem o comportamento novo |

## Há afrouxamento real de controle?
**afrouxamento real: não.** O delta só acrescenta recusa e faz contar o submódulo que o `ignore` escondia: o parecer anterior a uma troca só de submódulo, que antes seguia valendo, passa a ficar desatualizado. Os mutantes cujo alvo mudou acompanham o código novo, e a guarda de cada leitura continua coberta. A busca de commit pela mensagem (`:/texto`) passa a ser recusada nas funções, o que é mais estrito.

## Provas
- `tests.test_diff_entre_commits` e `tests.test_entrega_git_falha`: 52 testes, `OK`, na cópia de revisão.
- Duas sondas próprias em repositório temporário, com a versão da base e a revisada lado a lado: refs legítimas, formas que não são um commit, `ignore` do submódulo e várias bases comuns.
- Suíte e mutação das duas specs do diff: verdes no CI deste head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os dois módulos de teste, sondas locais e os checks do PR. O diff não traz dependência nem segredo.
