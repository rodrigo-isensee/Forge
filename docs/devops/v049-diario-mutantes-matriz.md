---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-matriz
commit: 9bf5dc2c58d9e9420e1ffdab71e37de626fedf5b
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Review de devops: v049 (diário: mutantes em matriz de 3 partes, PR 1433)

- ci: 9bf5dc2c58d9e9420e1ffdab71e37de626fedf5b verde

## Achados
- A1 (recomendado) tests/test_suite_partes.py:830 · o comentário diz que sem PARTE o passo "segue a fatia completa (padrão 1)"; com padrão 1 ele roda só a parte 1 (pos % 3 == 0), não a fatia inteira. Ajustar o texto.
- A2 (recomendado) .github/workflows/diario.yml:107 · PARTE do ambiente cai em "1" se ausente: rodar o passo sem a variável cobre só 1/3 da fatia em silêncio. Hoje a matriz sempre a define; considerar falhar se vazia.

## Detalhes
Aprovado. Escopo: `.github/workflows/diario.yml`, job `mutantes`.
- Matriz `parte: [1, 2, 3]` com `fail-fast: false`: uma parte vermelha não cancela as outras, e o exit 1 com mutante vivo (`ruim=1`, `exit "$ruim"`) segue intacto, sem `continue-on-error` (`R-VERIFY`). `timeout-minutes: 60` por job, agora para 1/3 da fatia.
- Ciclo de 30 dias mantido (`i % 30 != dia % 30`); a divisão `pos % 3` é sobre a posição dentro da fatia do dia, então as três partes são disjuntas e juntas cobrem a fatia (o teste novo executa o Python extraído do passo com PARTE 1, 2 e 3).
- `matrix.parte` entra pelo `env:` (`PARTE`), nunca interpolada em `run:`; valor controlado pelo próprio workflow, sem entrada externa. Ações seguem fixadas por SHA, checkout com `persist-credentials: false`, sem `permissions` novas (o job usa o padrão do arquivo), sem segredo novo.
- O job `cartao` usa `needs.mutantes.result`, que numa matriz agrega as três partes (qualquer falha dá não-success e abre a issue): comportamento correto. O nome do job mudou, mas `diario.yml` roda por agenda e não entra nos checks exigidos da `develop`/`homolog`/`main`.
- `tests/test_diario_mutantes_matriz.py` e a correção em `tests/test_suite_partes.py` (ambiente sem PARTE herdada da parte da suíte) são coerentes; o CI do head rodou a suíte nas 10 partes e passou.
- CI do head (`gh pr checks 1433`): todos os checks concluídos e verdes, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que aguardam parecer e rótulo; os `skipping` são jobs de push na `develop`, não deste PR. Nenhum commit depois de 9bf5dc2c além do head.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação (`command not found`), portanto a validação do YAML foi por leitura e pelo teste que extrai e executa o passo; instalação é de `scripts/preparar-estacao.sh`. Não rodei a suíte inteira (G3).

## Custo e rollback
Custo (`R-CUSTO`): o mesmo trabalho de mutantes dividido em 3 jobs paralelos, uma vez por dia; o total de minutos fica parecido, acrescido de 2 setups (checkout e setup-python, cerca de 1 min cada). Sem recurso novo nem serviço pago. Rollback: reverter o commit do PR devolve o job único de 60 min.
