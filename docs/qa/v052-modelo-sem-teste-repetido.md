---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: 783408570d5ae7f4e7539537e4c7cdb9e3436766
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: modelo de CI sem suíte repetida na junção (PR 2021)

Aprovado na revalidação do último acerto, com um recomendado antigo ainda aberto. Nada bloqueia.

afrouxamento real: não. O acerto só aperta a condição do pulo (uma só rodada no head e PR que nunca trocou de base) e atualiza texto e testes. No PR como um todo a validação do PR não muda, o check `ci` segue saindo e nenhuma regra protegida sai. O que se perde é a segunda execução da suíte na junção, para falha de fora da árvore, o que o PR declara.

- ci: 783408570d5ae7f4e7539537e4c7cdb9e3436766 verde
Lido em `gh pr checks 2021 --repo rodrigo-isensee/Forge`: os checks concluídos passam, inclusive suíte 1/10 a 10/10, as duas specs de mutação, o teto de pulados e a `catraca`; os pulados são os de push na develop e a cobertura informativa; os únicos vermelhos são `bateria` e `bateria (pareceres)`, que esperam os pareceres.

## Achados
- A3 (recomendado) templates/projeto/.github/workflows/ci.yml:113 · com a suíte pulada no push, o cache de dependências da branch base deixa de ser gravado; o PR seguinte a uma troca de lockfile não o acha e gasta minutos (lido, não reproduzido; o delta não trata).

## O que mudou (`ec6c6e3f..78340857`)
| Item pedido | Fronteira protegida | Evidência | Resultado |
|---|---|---|---|
| duas rodadas no head rodam a suíte | 1 rodada pula, 2 não | sonda: PR reaberto, base andada, troca de base, outro PR no mesmo head, todas as rodadas verdes | passou |
| base trocada, pedida ou automática, roda | os dois nomes de evento, em qualquer posição | sonda: três casos; a troca automática que falhou (base igual) pula | passou |
| lista de eventos vazia, cheia ou com falha roda | 0, 99, 100 e 101 eventos; 500, 403, resposta inválida e travada | sonda: 99 pula; os demais rodam; a travada corta em 30 s | passou |
| o caso comum pula | uma rodada verde | sonda: merge, squash e rebase, com eventos comuns (rótulo, revisão, merge) | passou |
| texto do modelo, do guia e do changelog confere | n/a | lido contra o passo do modelo | passou |

## Sonda, testes e mutação
- Sonda própria, fora do repositório: os passos `run` do modelo, na ordem PR e depois push, com `gh` de mentira, git real e o comando da suíte trocado por um `exit`. A condição dos jobs é reproduzida pela sonda, não pelo Actions.
- No head: `46/46 como esperado`. A mesma sonda contra o modelo de `ec6c6e3f`: `32/46`; os 14 casos que falham lá são os de suíte pulada onde agora roda (segunda rodada no head, troca de base, lista de eventos vazia, cheia ou com falha).
- Consulta real, só leitura, no PR 2022 já mesclado: a lista de eventos traz `labeled, ready_for_review, merged, closed, head_ref_deleted`, ou seja, não vem vazia nem cheia no caso comum.
- `python3 tests/test_modelo_ci.py`: `Ran 35 tests ... OK`. `python3 tests/test_modelo_sem_teste_repetido.py`: `Ran 18 tests ... OK`.
- Vermelho (`forge-testes --vermelho ec6c6e3f96d9836177f7bb30d8296eeb34381069 --modulos test_modelo_sem_teste_repetido`):
```
vermelho: base=ec6c6e3f96d9 head=783408570d5a módulos=test_modelo_sem_teste_repetido (restrito por --modulos)
revertidos à base: changelog.d/v052-modelo-sem-teste-repetido.md, skills/ci-cd/ci-de-projeto-privado.md, templates/projeto/.github/workflows/ci.yml
mantidos no HEAD: tests/mutantes/v052-modelo-sem-teste-repetido-2.json, tests/mutantes/v052-modelo-sem-teste-repetido.json, tests/test_modelo_sem_teste_repetido.py
tests.test_modelo_sem_teste_repetido.Juncao.test_eventos_vazios_ou_com_pagina_cheia_roda · H=ok · B=falha · prova (asserção)
tests.test_modelo_sem_teste_repetido.Juncao.test_pr_que_trocou_de_base_roda · H=ok · B=falha · prova (asserção)
tests.test_modelo_sem_teste_repetido.Juncao.test_sem_resposta_da_api_roda · H=ok · B=falha · prova (asserção)
tests.test_modelo_sem_teste_repetido.Juncao.test_sem_rodada_ou_com_mais_de_uma_roda · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=14; prova (asserção)=4
```
- Mutação: não rodada à mão (carga); valem os dois checks `mutação (specs do diff)` verdes no sha. `forge-mutante --cobertura --base ec6c6e3f96d9836177f7bb30d8296eeb34381069`: as linhas de guarda mudadas estão cobertas, um mutante por operando; a única sem mutante é texto (comentário da permissão).

## Consequência aceita
Um PR reaberto ou com mais de uma rodada no mesmo head passa a rodar a suíte na junção, mesmo com todas verdes. É o lado conservador pedido.

## Não verificado
O fluxo de PR e push num repositório real com o modelo; a leitura dos eventos com o token do Actions e só as permissões do modelo, em especial em repositório privado (se falhar, a suíte roda e o pulo nunca acontece); o cache do Actions; e a condição sugerida para o job de publicação.
