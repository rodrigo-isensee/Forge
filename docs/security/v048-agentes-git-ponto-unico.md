---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-agentes-git-ponto-unico
commit: bbae65a7bd1d9822381f549a1e5efe39bdc884c6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 GIT-FORA-DO-PONTO-UNICO, parte de hooks/agentes.py (E14.498), volta 1

Gatilhos: hook (fora do sandbox), execução de comando vindo da config da pasta, ambiente herdado do processo.

## Delta lido
`forge-check parecer delta` (b4af760c..bbae65a7): nenhum arquivo do domínio mudou. Fora dele, só `tests/mutantes/v048-agentes-git-ponto-unico.json`, que ganhou o mutante da guarda `hooks/agentes.py:1126`: tirar `GIT_NEUTRO` do `cat-file` do lote. Ele foi declarado equivalente. A rodada anterior fica no git, no commit 1229a8d8.

## Conferência
- O código não mudou. `hooks/agentes.py:1125-1128` segue igual ao que foi aprovado em b4af760c: sem as GIT_* herdadas, com `GIT_SEM_TRANSPORTE` e com `GIT_NEUTRO`.
- A equivalência se confirma. `GIT_NEUTRO` (`bin/forge-check:605`) só zera três chaves: `core.fsmonitor`, `core.hooksPath` e `log.showSignature`. `cat-file --batch-check` não lê o índice, não dispara hook e não imprime log. Fiz uma sonda local descartável com uma pasta hostil: `core.fsmonitor` e `gpg.program` apontando para um script que cria uma marca, hooks em `.git/hooks`, `log.showSignature=true`. Rodei o lote sem `GIT_NEUTRO`, só com a receita de ambiente. Saiu `commit` para o sha presente e `missing` para o ausente, e nenhuma marca foi criada. No controle, `git status` e `update-ref` na mesma pasta criaram as marcas do fsmonitor e do hook. Ou seja, a sonda é sensível.
- O equivalente não esconde caminho em que `GIT_NEUTRO` importa. O único caminho em que o `cat-file` rodaria outro processo é a busca preguiçosa do clone parcial, e essa fica fechada por `GIT_SEM_TRANSPORTE`. A guarda dela continua com mutante morto pelo teste do clone parcial, na mesma spec. A opção fica no código pela receita única, o que é defesa em profundidade, sem custo.
- Apliquei o mutante à mão. `python3 -m unittest tests.test_hook_agentes_git` deu 2 testes OK, coerente com a declaração de equivalente. Depois restaurei o arquivo.
- O lote continua sem rodar comando vindo da config da pasta. A entrada segue filtrada por `SHA_COMPLETO.fullmatch` (`hooks/agentes.py:1120`).
- O A1 recomendado do review (uma função do forge-check que devolva o ambiente do ponto único) é do `tech-lead` e vira cartão. Não há achado de segurança nele: a receita de hoje está correta.
- ci: bbae65a7bd1d9822381f549a1e5efe39bdc884c6 verde

O CI acima é o run 46290985217, concluído com sucesso no headSha bbae65a7. Passaram as suítes 1/5 a 5/5, os passos, os pareceres, python 3.14, as verificações longas, a instalação, o teto de pulados e a catraca.

## Riscos aceitos e ferramentas
Não há risco aceito. Usei leitura estática, a sonda local em pasta temporária (removida) e o mutante aplicado à mão. O varredor de segredos, o SAST, o auditor de dependências, os linters de workflow e o varredor de imagens não estão no PATH. Registro a lacuna e não instalei nada. O delta não toca workflow, dependência nem segredo.
