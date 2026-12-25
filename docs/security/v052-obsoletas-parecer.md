---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-obsoletas-parecer
commit: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052 E900.17 (PR 1735)

- ci: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4 verde

## Gatilhos
Gatilhos: CI/CD (workflow com `actions: write`)

## Achados

## Sondas

## Detalhe dos achados
Aprovado, sem achado.

- **Nome do ramo e do arquivo:** em `.github/workflows/obsoletas.yml:42` o nome do ramo entra entre aspas no padrão do `case` e vale como texto literal. Os dois nomes chegam por variável (`env` na linha 29, leitura com `read -r` na linha 41), sem expressão do Actions dentro do `run:`. Conferido com o script real do job e um `gh` falso, em 16 combinações de ramo e arquivo com curinga, alternativa, aspas e substituição de comando: nenhum comando executado e nenhum curinga interpretado.
- **Código junto do parecer:** um arquivo fora da lista basta para o cancelamento seguir (`tests/test_obsoletas_parecer.py`, `test_parecer_de_devops_junto_de_codigo_cancela`); outro documento de `docs/devops/` também cancela.
- **Efeito do job:** ele só decide se rodadas anteriores do mesmo ramo param. Não aprova check, não entra em agregador, e o commit novo continua com a sua própria rodada do CI.
- **Permissões e gatilho:** sem mudança. Segue `pull_request`, só para ramo do próprio repositório, com `contents: read` e `actions: write` no job.
- **Afrouxamento real: não.** Nenhum check, permissão ou exigência de merge muda; só deixa de ser interrompida uma rodada de testes já em andamento.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, `tests.test_obsoletas_parecer` e `tests.test_ci_nao_cancela_parecer` (11 testes, OK) e a sonda local descrita acima; a mutação do diff passou no CI. `actionlint`, `zizmor` e `gitleaks` ausentes nesta estação: o workflow não passou por eles aqui.
