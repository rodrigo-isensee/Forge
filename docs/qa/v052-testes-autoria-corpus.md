---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-autoria-corpus
commit: ba3f936309fa101d8dc64988689a3fd631afc3b8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, testes de autoria e do corpus (E900.667, PR 1939)

PR só de testes e fragmento de changelog; nenhuma ferramenta muda. Os dois testes passam no head e caem quando a ferramenta erra.

afrouxamento real: não. Nenhum controle fica mais fraco: as comparações retiradas do teste do corpus conferiam literais com eles mesmos, e o lugar delas é ocupado por respostas do `gh` falso e duas execuções do `forge-fechar`. Em `area_sem_o_forge`, o recorte dos envios novos deixa de fora só o que as asserções anteriores do mesmo teste já exigem vazio; entre elas e o primeiro caso não há publicação.

- ci: ba3f936309fa101d8dc64988689a3fd631afc3b8 verde

CI lido por `gh pr checks 1939`: suíte 1/10 a 10/10, instalação, mutação e catraca em pass; pendente só a bateria que espera o parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.667, corpus roda o script | `test_corpus_da_plataforma_o_fechado_sem_merge_so_vem_pela_lista_da_branch` | PR fechado sem merge; sha do PR da branch | passou |
| E900.667, falso de commits/pulls | `test_falso_de_commits_pulls_nao_devolve_o_fechado_sem_merge` | forma da chamada ao `gh` falso | passou |
| E900.667, cada caso conta só os seus envios | `test_publicar_clone_fora_da_area_ignora_registro_proprio` | recusa sem envio, caso a caso | passou |

## Cenários e resultado real
No head, sem mudança: os dois testes do corpus (2 de 2) e o de autoria (1 de 1) passaram.

Mudanças de propósito nas ferramentas, uma por vez, num clone descartável e desfeitas depois. "Base" é o mesmo teste na versão do Base-sha `a6db72eb6a688879da36fc1e0bd6d184b0ddb02e`, rodado contra a mesma mudança.

| Mudança | Teste do head | Teste da base |
|---|---|---|
| `forge-fechar` lê os PRs por `commits/<sha>/pulls` | o do corpus cai na recusa esperada (saída 0 no lugar de 1); o do falso passa | o do corpus passa |
| `forge-fechar` deixa de conferir o sha do PR da branch | o do corpus cai na mescla com os sha gravados (saída 1 no lugar de 0); o do falso passa | o do corpus passa |
| `origin_do_forge` trata a âncora ilegível como "não é o Forge" | cai 1 caso, o da âncora, pelo código de saída | caem 3 casos: o da âncora e os dois seguintes |
| `parecer publicar` envia e recusa com a saída certa, só no caso da âncora ilegível | cai 1 caso, o da âncora, na comparação dos envios | caem 3 casos |
| O mesmo envio indevido, só no primeiro caso da lista | cai 1 caso, o primeiro, na comparação dos envios | caem os 9 casos |

As duas últimas linhas cobrem o que o autor declarou não exercitado: envio indevido com o código de saída certo. O teste do head o vê e aponta só o caso que enviou.

## O que não foi feito
- `forge-testes --vermelho`: não rodado. Não há implementação nova a retirar; a prova de que os testes caem são as mudanças acima.
- `forge-mutante`: o PR não muda linha de guarda e não tem spec; a mutação é a do CI.
- Suíte inteira e os demais testes dos dois arquivos: não rodados aqui; vale o CI do mesmo sha.

## Limite observado
No `gh` falso, a resposta de `commits/<sha>/pulls` não depende do sha pedido; as duas sondas desse endereço conferem o filtro por estado, não a seleção por commit.

## Parecer
Aprovado.
