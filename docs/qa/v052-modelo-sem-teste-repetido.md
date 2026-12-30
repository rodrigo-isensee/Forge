---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: c98e9b152537bbccc8c7aedd16a682aebb264570
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-30
---
# QA: modelo de CI sem suíte repetida na junção (PR 2021)

Aprovado, com quatro recomendados. Nenhum bloqueia.

afrouxamento real: não. A suíte só deixa de rodar no push quando a mesma árvore já passou por ela no PR; o check `ci` segue saindo, a validação do PR não muda e nenhuma regra protegida sai. O que se perde é a segunda execução como rede para falha de fora da árvore (limite declarado no PR) e o caso do primeiro achado.

- ci: c98e9b152537bbccc8c7aedd16a682aebb264570 verde
Lido em `gh pr checks 2021`: todos os checks concluídos passam, inclusive suíte 1/10 a 10/10, mutação da spec e catraca; os pulados são os de push na develop e a cobertura informativa; o único pendente é a espera do parecer.

## Achados
- A1 (recomendado) templates/projeto/.github/workflows/ci.yml:81 · rodada que falhou e foi reexecutada até ficar verde conta como verde (a lista traz só a última tentativa): o push pula a suíte, ao contrário do "vermelha nunca é passada por cima". Exigir `run_attempt` 1 fecharia.
- A2 (recomendado) changelog.d/v052-modelo-sem-teste-repetido.md:2 · o passo manda separar o publicar em outro job sem dizer a condição: com `needs` na suíte, ou abaixo do `ci` sem `!cancelled()`, ele é pulado junto. Dizer a condição (lido, não reproduzido).
- A3 (recomendado) templates/projeto/.github/workflows/ci.yml:94 · com a suíte pulada no push, o cache de dependências da branch base deixa de ser gravado; o PR seguinte a uma troca de lockfile não o acha e gasta minutos (lido, não reproduzido).
- A4 (recomendado) templates/projeto/.github/workflows/ci.yml:106 · a linha que lê a árvore testada não tem mutante declarado (`forge-mutante --cobertura` sai 1). O teste do nome do passo compara o valor, por leitura.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 mesma árvore já verde no PR não repete | CT-01 | junção por merge, squash e rebase | passou |
| CA-2 vermelho nunca é aproveitado | CT-02, CT-03 | uma rodada vermelha entre verdes | passou; ressalva da reexecução (A1) |
| CA-3 rodada não concluída ou cancelada | CT-04 | cancelada, em andamento | passou |
| CA-4 conteúdo novo na junção | CT-05 | base andada, com e sem rodada nova | passou |
| CA-5 sem PR | CT-06 | envio direto, sozinho ou sobre a junção | passou |
| CA-6 na dúvida, roda | CT-07 | 500, 403, resposta inválida, travada | passou |
| CA-7 check `ci` sai com o motivo | CT-01, CT-08 | pulo por prova e por documento | passou |
| CA-8 projeto existente consegue copiar | CT-09 | cada trecho do diff tem passo | passou; ressalva do job separado (A2) |

## Cenários e resultado real
Sonda própria, fora do repositório: os passos `run` do modelo, na ordem PR e depois push, com `gh` de mentira (respostas filtradas pelo `jq`), git real e o comando da suíte trocado por um `exit`. A condição dos jobs é reproduzida pela sonda, não pelo Actions. Resultado no head: `26/26 como esperado`.

| Cenário | Situação | Suíte no push |
|---|---|---|
| CT-01 | PR verde; junção por merge, squash ou rebase | pulada, `ci` verde, motivo com árvore, PR e rodada |
| CT-02 | PR vermelho mesclado; vermelha e depois verde; verde, vermelha, verde (rodadas distintas, mesmo head) | roda |
| CT-03 | vermelha em commit anterior do PR, head final verde | pulada (a árvore final foi testada) |
| CT-04 | outra rodada do head cancelada ou em andamento | roda |
| CT-05 | base andada depois da rodada; base andada e PR rodado de novo | roda; pulada |
| CT-06 | envio direto; commit direto depois da junção no mesmo push | roda |
| CT-07 | API 500, 403 ou resposta inválida em cada uma das 3 leituras; leitura travada (corta em 30 s) | roda |
| CT-08 | PR só de documento, com e sem base andada | pulada pela detecção, como antes |
| CT-09 | hunks do diff contra o passo a passo (permissões, saídas, passo da prova, condição, 2 passos da suíte, último passo do `ci`) | todos cobertos; o resto é comentário |
| CT-10 | rodada vermelha reexecutada até ficar verde | pulada (A1) |

A mesma sonda contra o modelo da base (`6cfa03ff`) dá `20/26`: os 6 casos que esperam pulo pela prova rodam a suíte lá.

Leitura na API real, só consulta: a lista de rodadas traz uma entrada por rodada, com a última tentativa (`52800360219 na lista: tentativa=3`); o filtro do PR mesclado achou o PR 2012 no commit `6cfa03ff` e deixou de fora os abertos, que vêm com `merged_at` nulo; o nome do passo de árvore do CI da fábrica vem com a expressão resolvida. A reexecução de uma rodada que antes falhou não foi observada na API real: o CT-10 assume que a conclusão listada é a da última tentativa.

## Testes, vermelho e mutação
- `python3 tests/test_modelo_ci.py`: `Ran 35 tests ... OK`. O módulo novo não foi rodado à mão (restrição de carga do brief); ele passa nas partes da suíte no CI do sha.
- Vermelho (`forge-testes --vermelho 6cfa03ff01fefebadf907e0fa4762364c83f52ce --modulos test_modelo_ci`):
```
vermelho: base=6cfa03ff01fe head=c98e9b152537 módulos=test_modelo_ci (restrito por --modulos)
revertidos à base: changelog.d/v052-modelo-sem-teste-repetido.md, templates/projeto/.github/workflows/ci.yml
tests.test_modelo_ci.CheckObrigatorio.test_nunca_verde_sem_a_suite_num_pr_com_codigo · H=ok · B=falha · prova (asserção)
tests.test_modelo_ci.CheckObrigatorio.test_so_documento_aceita_suite_pulada_e_nada_mais · H=ok · B=falha · prova (asserção)
tests.test_modelo_ci.SuitePesada.test_suite_pula_so_quando_a_deteccao_diz_documento · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=32; prova (asserção)=3
```
- Mutação: não rodada à mão (carga). Vale o check `mutação (specs do diff) (tests/mutantes/v052-modelo-sem-teste-repetido.json)`, verde no sha (run 52800479160, job 163439421278).
- Cobertura: `sem mutante · templates/projeto/.github/workflows/ci.yml:106` é a única linha sem mutante que não é só texto (A4). O modelo não está entre os caminhos da fábrica que exigem mutante declarado.
- `shellcheck` no passo novo: só o aviso informativo SC2153. `actionlint` ausente na estação.

## Não verificado
O fluxo de PR e push num repositório real com o modelo, as duas permissões num repositório privado e o comportamento de pulo em cadeia e de cache do Actions (A2 e A3).
