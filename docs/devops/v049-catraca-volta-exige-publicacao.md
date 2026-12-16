---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-volta-exige-publicacao
commit: 8ee658d17c4881986130145e7abb7da456bf0e47
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-15
---
# Review de devops: v049, volta da exigência de publicação na catraca (PR 1512, E1.2343)

Gatilho: classe C (o `forge-check pr` pediu devops pelo passo `Publicações do PR` do `ci.yml` e pela transição do job de pareceres). Escopo: diff `265e408f..8ee658d1`. O diff não altera `.github/`, `Dockerfile*`, `compose*` nem IaC: muda `tests/catraca.py`, testes e specs de mutante. O que se avaliou foi como o `ci.yml` já existente se comporta com o script novo.

- ci: 8ee658d17c4881986130145e7abb7da456bf0e47 verde via 3c165a3a7a64efc639ac74ee688997bb63b86d4f

## Achados

## Detalhes
Aprovado.

- Transição (`ci.yml`, passo "Parecer de review"): o job roda o `catraca.py` da base (`HEAD^1`) e só passa `--publicacoes` se o `--help` dele o declara. Com a base sem a opção (este PR), o job segue como antes e o argparse não recusa argumento desconhecido. Com a base já com a opção (PRs seguintes), o JSON gravado pelo passo anterior entra. Não há janela em que o argumento vá a um script que o desconhece nem em que o script novo rode sem o JSON: sem `--publicacoes`, o parecer que aprova reprova (falha fechada em `publicacoes_do_cli`), e o `--pr` vem de `PR_NUMBER` no `env` do passo.
- Passo `Publicações do PR`: só leitura da API com `github.token`, `permissions` do job mínimas (`contents`, `checks`, `statuses`, `issues`, `pull-requests`, todas `read`), nenhuma entrada de PR interpolada em `run:` (tudo por `env`), `rm -f` do JSON antes, falha fechada em leitura ruim, truncada ou fora da forma. O script roda com `env -u TOKEN_DE_LEITURA`, sem token. Nada escreve na `main` (`R-MAIN`) nem altera proteção, ruleset ou segredo (`R-CONFORMIDADE`).
- `R-VERIFY`: sem `continue-on-error`, `[skip ci]`, check desligado ou teste pulado no diff.
- `R-CUSTO`: nenhum job, matriz ou artefato novo; o passo lê a API e custa segundos. Os jobs do head somaram menos de 1 minuto cada, exceto as specs de mutante (51 s a 16 s).
- Rollback: reverter o commit de `tests/catraca.py` volta ao comportamento anterior; o `ci.yml` independe da versão do script, pelo teste do `--help`.
- Ferramentas: `actionlint` e `zizmor` não estavam no PATH desta estação, e o `ci.yml` não mudou neste diff; ausência registrada, sem efeito sobre o veredito (instalação por `scripts/preparar-estacao.sh`).

## Custo e rollback
Zero minutos novos de CI e nenhum recurso novo (`R-CUSTO`). Volta: reverter o PR.
