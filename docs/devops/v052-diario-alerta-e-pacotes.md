---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-diario-alerta-e-pacotes
commit: 947cacb2e4b784fce0d540b320732673980ea08c
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-30
---
# Review de devops: v052 (aviso e pacotes do teste diário, PR 2006)

## Detalhes
Aprovado, sem achados. O `diario.yml` muda em dois comandos: o `apt-get update` lê só as fontes do Ubuntu e a busca da issue aberta passa a filtrar pelo autor do fluxo (`--app github-actions`).

- ci: 947cacb2e4b784fce0d540b320732673980ea08c verde

afrouxamento real: não. O filtro por autor é mais estrito que a busca anterior, e o `update` restrito reduz o que é lido; a falha do `update`, a falta de pacote e as conferências do `env` seguem reprovando o passo. A mudança toca arquivo protegido (`.github/workflows/`), o que é regra da catraca e não abrandamento.

### Gatilho, permissões, tempo e custo
Iguais aos de hoje: `on`, `concurrency`, `permissions`, `runs-on`, matriz, `timeout-minutes` e ações fixadas não mudam. Nenhum job, passo, cache, artefato ou segredo novo (`R-CUSTO`). O `update` passa a ler menos fontes, sem tempo a mais.

### Instalação de pacotes
As duas linhas de `apt-get` são idênticas às do `ci.yml` (conferido por leitura e por `test_os_comandos_do_apt_sao_os_mesmos_do_ci`). Valem na imagem do diário: os dois fluxos usam `ubuntu-26.04`, e no head revisado o passo do `ci.yml` com essas linhas concluiu com sucesso numa parte da suíte.

### Aviso
- **Autor:** consulta de leitura no repositório, com as mesmas opções de busca e `--app github-actions` (estado `all`), devolveu as issues 1548 (aberta), 1371 e 961, todas do app. O aviso continua na 1548.
- **Outro autor:** issue de mesmo título aberta por outra conta deixa de receber o aviso, e o fluxo abre a sua. É o efeito pretendido.
- **Se a busca falhar:** o passo roda no `bash -e` padrão, e a atribuição que falha encerra o passo antes do `comment` e do `create`. O aviso não sai, e o job `cartao` fica vermelho na execução. Já era assim na `develop`: a mudança só acrescenta o filtro, na mesma chamada.

### Conferências
- Local: `tests/test_diario_alerta_e_pacotes.py`, 6 testes, OK. Suíte e mutação são as do CI, concluídas sem vermelho (incluída a spec `tests/mutantes/v052-diario-alerta-e-pacotes.json`).
- `actionlint` e `zizmor` não estão na estação; os dois passos rodaram com sucesso no CI do head (job `bateria (passos)`). `shellcheck` está na estação.
- O fluxo não foi disparado. Ele roda agendado a partir da branch padrão, então a mudança só vale quando chegar lá.

## Custo e rollback
Sem recurso novo nem runner pago. Volta: reverter o PR; não há estado persistido nem migração.
