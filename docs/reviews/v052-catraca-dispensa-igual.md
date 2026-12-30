---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-dispensa-igual
commit: c463704544924275daf108840904928ffba31865
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 2023 (E900.1225)

## Parecer
Aprovado, com um achado recomendado sobre o texto do PR. A dispensa do dia a dia passa a recusar o que as outras ferramentas não aceitam como parecer, e a contagem do uso reconhece mais formas de escrever o mesmo uso.

afrouxamento real: não. A mudança só acrescenta recusas: nenhuma condição que recusava saiu, nenhum nome saiu da lista contada e nenhuma contagem antiga mudou. O rótulo é pedido porque `tests/catraca.py` é arquivo de controle.

### `origem_do_parecer`: a da develop ou uma recusa a mais?
Sim, pela leitura e pela execução.
- O laço da busca e a escolha do status mais novo são os mesmos da `develop`. As três conferências novas vêm depois da escolha e só levantam; nenhuma troca o status escolhido.
- Quem chama trata qualquer exceção como "o rótulo segue pedido".
- Um reprovado mais novo num commit anterior continua visto, mesmo com pasta recusada entre os dois commits. Há teste e mutante para isso.

Sonda: as duas versões da função, lado a lado, em 120 repositórios sorteados (pastas aceitas e recusadas, arquivo apagado, ligação simbólica, outro arquivo no meio) com 8 conjuntos de statuses cada. São 960 comparações:

| Resultado | Casos |
|---|---|
| mesmo status nas duas | 312 |
| recusa igual nas duas | 276 |
| recusa a mais no head | 372 |
| status diferente, ou recusa a menos | 0 |

As três recusas novas apareceram na sonda (179, 143 e 50 casos).

### Contagem do uso
As formas indiretas entram em chave própria, então não cobrem um uso direto novo. Em 707 arquivos Python lidos do repositório, nenhuma contagem antiga mudou.

### O diff cabe no que o corpo diz?
No comportamento, sim. O corpo só não cita o ajuste numa spec de mutação que já existia (A1). Li os três mutantes ajustados: as guardas são as mesmas, dois acompanham o texto novo do código e um aponta para outro teste. A mutação dessa spec passou no CI, então nenhuma guarda ficou sem prova.

### Junção com a develop
`git merge-tree` com a `develop` em 8a868fa30 (já com os PRs 2022 e 2015): sem conflito. Os ids dos mutantes novos não existem nela. A árvore junta não foi testada aqui.

## Achados
- A1 (recomendado) tests/mutantes/v048-catraca-so-quando-afrouxa-5.json:12 · o corpo do PR diz "tudo em tests/catraca.py" e não cita que 3 mutantes desta spec mudaram, um deles com outro teste; acrescente uma linha ao corpo, sem commit

## Provas
- `python3 -m unittest tests.test_catraca_dispensa_igual`: 12 testes, `OK`. Com as duas funções da `develop` no lugar, 6 dos 12 falham, como o PR declara.
- `python3 -m unittest tests.test_catraca_so_quando_afrouxa`: 26 testes, `OK`.
- Suíte e mutação: as do CI do commit revisado, com as duas specs do diff verdes. Não foram rodadas aqui.

- ci: c463704544924275daf108840904928ffba31865 verde
