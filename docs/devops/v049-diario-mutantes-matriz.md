---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-matriz
commit: 932c73c3cbd5c6fcd28becd58130f4a19303d023
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Review de devops: v049 (diário: mutantes em matriz de 3 partes, PR 1433)

- ci: 932c73c3cbd5c6fcd28becd58130f4a19303d023 verde

## Detalhes
Revalidação no head 932c73c3, só o delta desde 9e1fe547 (volta E1.1787), por instância que não é a autora. Aprovado.
- Delta no domínio: `.github/workflows/diario.yml:122-126`. O A2 anterior (PARTE caía em "1") foi resolvido: PARTE ausente ou fora de 1..3 sai 1 por `sys.exit`, o `bash -e` do passo aborta e o job fica vermelho em vez de verde com fatia vazia. O A1 (comentário em tests/test_suite_partes.py) também não aparece mais. `PARTE` segue só por `env:`, sem interpolação em `run:`; `fail-fast: false` e o exit 1 com mutante vivo seguem intactos, sem `continue-on-error`.
- Mutação e pronto: rodados fora do sandbox pelo Controlador no 932c73c3 (12 de 12 mutantes mortos, M8 a M12 inclusos; pronto em python 3.14 rc 0). O `forge-mutante` no sandbox recusa por carga fixa 1.00 (conserto em curso); não conto essa recusa como reprovação e uso o log do Controlador. O python 3.12 só o CI prova, e ele passou nas 10 partes.
- CI do head: `gh pr checks 1433` concluído e verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo; os `skipping` são jobs de push na `develop`.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação; a validação do YAML foi por leitura e pelos testes que extraem e executam o passo. Instalação é de `scripts/preparar-estacao.sh`.

Escopo anterior (9bf5dc2c): `.github/workflows/diario.yml`, job `mutantes`.
- Matriz `parte: [1, 2, 3]` com `fail-fast: false`: uma parte vermelha não cancela as outras, e o exit 1 com mutante vivo (`ruim=1`, `exit "$ruim"`) segue intacto, sem `continue-on-error` (`R-VERIFY`). `timeout-minutes: 60` por job, agora para 1/3 da fatia.
- Ciclo de 30 dias mantido (`i % 30 != dia % 30`); a divisão `pos % 3` é sobre a posição dentro da fatia do dia, então as três partes são disjuntas e juntas cobrem a fatia (o teste novo executa o Python extraído do passo com PARTE 1, 2 e 3).
- `matrix.parte` entra pelo `env:` (`PARTE`), nunca interpolada em `run:`; valor controlado pelo próprio workflow, sem entrada externa. Ações seguem fixadas por SHA, checkout com `persist-credentials: false`, sem `permissions` novas (o job usa o padrão do arquivo), sem segredo novo.
- O job `cartao` usa `needs.mutantes.result`, que numa matriz agrega as três partes (qualquer falha dá não-success e abre a issue): comportamento correto. O nome do job mudou, mas `diario.yml` roda por agenda e não entra nos checks exigidos da `develop`/`homolog`/`main`.
- `tests/test_diario_mutantes_matriz.py` e a correção em `tests/test_suite_partes.py` (ambiente sem PARTE herdada da parte da suíte) são coerentes; o CI do head rodou a suíte nas 10 partes e passou.
- CI do head (`gh pr checks 1433`): todos os checks concluídos e verdes, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que aguardam parecer e rótulo; os `skipping` são jobs de push na `develop`, não deste PR. Nenhum commit depois de 9bf5dc2c além do head.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação (`command not found`), portanto a validação do YAML foi por leitura e pelo teste que extrai e executa o passo; instalação é de `scripts/preparar-estacao.sh`. Não rodei a suíte inteira (G3).

## Custo e rollback
Custo (`R-CUSTO`): o mesmo trabalho de mutantes dividido em 3 jobs paralelos, uma vez por dia; o total de minutos fica parecido, acrescido de 2 setups (checkout e setup-python, cerca de 1 min cada). Sem recurso novo nem serviço pago. Rollback: reverter o commit do PR devolve o job único de 60 min.
