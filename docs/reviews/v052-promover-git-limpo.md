---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 8a6fac937d721ca4b4d99dab3ef13b9e1f4d5b3c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a promoção só lê o repositório do projeto (PR 1987, E900.998, volta 2)

- ci: 8a6fac937d721ca4b4d99dab3ef13b9e1f4d5b3c verde

## Achados
- A2 (recomendado) scripts/promover-homolog.py:135 · a forma aceita do endereço repete, com outra lista, a regra `REMOTO` do `bin/forge_pareceres.py`, que o hook da promoção usa; o ssh sem usuário passa aqui e não lá; depois dos dois PRs, deixar uma fonte só
- A3 (recomendado) tests/test_promover_homolog.py:96 · o PR 1986 cria o mesmo `.gitconfig` no `setUp` que herda deste: sem conflito de texto, mas 36 testes dão erro na junção; o que entrar por último tira a linha repetida do `tests/test_hook_promocao_sai_do_rascunho.py`

## Parecer
**Aprovado.** O delta faz o que a volta pediu: a promoção só busca o repositório declarado no manifesto e diz por extenso as três branches que lê. O achado aberto da rodada anterior (o guia sem as variáveis do ambiente) está resolvido. Os dois achados acima não são defeito deste PR sozinho e não devolvem a entrega.

afrouxamento real: não. O delta só acrescenta recusas (endereço, transporte, pacote de outro endereço, config do ambiente) e reduz o que a busca grava. Nenhuma conferência, código de saída ou teste saiu; os mutantes antigos que mudaram só acompanham o trecho novo.

## Revalidação (E900.998)
Delta lido: de `7496a1b5136733bf59333a550b63216899c08152` a `8a6fac937d721ca4b4d99dab3ef13b9e1f4d5b3c`, pelo `forge-check parecer delta`.

- **O endereço.** A conferência lê o endereço pela mesma função e com a mesma config da busca que vem logo depois, então as duas veem o mesmo valor. A forma é lista fechada, montada do `repository` do manifesto ao lado do script. A recusa diz a correção e não mostra o endereço.
- **A busca por extenso.** Pede `develop`, `homolog` e `main`, sem tags e sem o mapa da config. O teste compara as refs depois da busca, também com o mapa que gravaria fora das remotas.
- **O que deixou de ser atualizado não faz falta.** O script só lê as três branches; o `forge-check pr` da release recebe o sha da develop e a base `main`; a retro dos erros lê arquivos. O `bin/forge-fechar` chama só o modo de conferência, que não busca, e busca ele mesmo o que usa. A leitura de tags fica no `release.yml` e na medida de antes da release, que não dependem desta busca. Os pareceres mesclados estão na história da develop, que entra por merge commit.
- **O guia e o fragmento.** Dizem o que o script faz, inclusive o que a busca herda do ambiente e onde gravar o resto.
- **Os testes.** O `ssh` falso fica na config do usuário de teste: a conferência não ganhou exceção de teste. Cada guarda nova tem mutante declarado, e as specs do diff estão verdes no CI.

## Com o PR 1986
Lido no head `fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984`. As duas regras aceitam o repositório do manifesto em https e em ssh com usuário; diferem no A2. O `git merge-tree` junta os dois sem conflito de texto, mas os testes dos dois se chocam (A3). Tirada a linha repetida numa árvore descartável, os dois módulos do hook passam.

## O que rodei
- `tests.test_promover_git_limpo`: 15 testes, OK.
- Na junção com o PR 1986: `tests.test_hook_parecer_git_limpo` (14 testes, 12 erros) e `tests.test_hook_promocao_sai_do_rascunho` (31 testes, 24 erros); sem a linha repetida, 14 e 31, OK.
- As duas regras de endereço sobre a mesma tabela de 60 formas.
- A suíte e a mutação são as do CI.
