---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-agregador-permissoes
commit: c58a527fb5d61553b7f65987de1304abd418da77
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 E14.67 (CATRACA-AGREGADOR-PERMISSOES, E14.53), 1ª rodada no c58a527f

## Gatilhos
Gatilhos: workflow de CI (permissões do token), controle do Forge (a catraca, check exigido)

- ci: c58a527fb5d61553b7f65987de1304abd418da77 verde

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Diff lido inteiro (`git diff 4222d7ee..c58a527f`, 3 arquivos, 12 linhas adicionadas, nenhuma removida).

- **O que aperta:** `.github/workflows/catraca.yml:76` dá ao job agregador `catraca` um `permissions: {}` próprio; antes ele herdava o `contents: read` do topo (`catraca.yml:10-11`). O job só lê `needs.conferencia.result` por `env:` (`catraca.yml:81-85`): não faz checkout, não chama a API e não usa o token. O check run continua sendo criado pela plataforma, sem depender das permissões do token, e o nome do check (`catraca.yml:70`) não muda. Com o token sem escopo, um passo injetado no agregador não leria nem o conteúdo do repositório.
- **O que fica igual:** o job `conferencia` (`catraca.yml:27-31`) mantém o mesmo bloco de permissões, só de leitura. O topo continua com `contents: read`. Nenhum job ganhou permissão e nenhum gatilho, `if`, `needs` ou `concurrency` mudou. Com isso, nenhum job do arquivo herda mais o topo.
- **O teste:** `tests/test_ci_local.py:1205-1211` isola o bloco do job `catraca` e exige `    permissions: {}` no cabeçalho, antes de `steps:`. Rodei o teste no head e deu OK. Tirei a linha 76 numa cópia e o teste falhou (1 falha). Depois restaurei o arquivo, e a árvore ficou limpa. Um comentário ou uma chave mais funda não casam, porque a regex é ancorada no início da linha e na indentação exata.
- **Fora de escopo, sem caminho de ataque:** um `permissions: {}` no topo protegeria por padrão os jobs que forem criados no futuro. Hoje os dois jobs já declaram as próprias permissões, então não registro achado.
- **CI do #977 no `c58a527f`:** conferi o `headSha` nos runs CI 46184976260 (success) e Catraca 46184976348. Passam as cinco partes da suíte, as quatro baterias, `bateria (espera parecer)`, a instalação, o teto de pulados e a árvore provada. Só `catraca (conferência)` e `catraca` falham, ambas por espera: o log traz R-CONFORMIDADE ("mudança em .github/workflows/catraca.yml"), porque falta o rótulo `afrouxa-regra`, que o dono aplica depois do último push. É a espera que o brief exclui, não um defeito.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei git, a biblioteca padrão e o `gh`, só para ler checks e logs. O ambiente não tem o linter nem o auditor de workflows (lacuna registrada). Não rodei o detector de segredos, porque o diff não traz segredo nem credencial.
