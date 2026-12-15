---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.9
branch: melhoria/v049-release-0499b
commit: 80ee33d49eb441bb681aad2eea2014928dc09a3c
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-15
---
# Review de devops: release-0.49.9

Leva `origin/main` (7e7a8a62) até 80ee33d4, a junção da marca do PR 1503. Aprovado: sem defeito provado e sem requisito ou segurança com gatilho violado.

- ci: 80ee33d49eb441bb681aad2eea2014928dc09a3c verde via 1a81eea03be5338276613f3bcc55112c69c67f79

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:1 · `actionlint` e `zizmor` ausentes nesta estação: os dois workflows alterados não passaram pelo portão local; só a leitura e o CI do PR 1503 verde. Instalar pelo preparar-estacao.

## Detalhes
Arquivos da leva dentro do domínio devops: `.github/workflows/ci.yml`, `.github/workflows/diario.yml`, `scripts/jarvis`, `scripts/promover-homolog.py`. Nenhum `Dockerfile`, `compose*` ou IaC; `dependabot.yml` intacto.

- `ci.yml:810` (`mutacao-lista`) e `:844` (`mutacao`): `permissions: contents: read`, `timeout-minutes` (5 e 20), `persist-credentials: false`, ações nos mesmos SHAs já usados no arquivo (checkout v4.4.0, setup-python v7.1.0). Entrada não confiável (`github.base_ref`, `matrix.spec`) passa por `env`, nunca interpolada em `run:`. A spec só entra na matriz se casar `^tests/mutantes/[A-Za-z0-9._-]+\.json$`; nome fora do padrão reprova em vez de sumir. Gatilho `pull_request` (não `_target`), sem segredo: sem superfície de fork. Perna vazia passa sem rodar, então o job nunca fica `skipped`.
- `ci.yml:872` (agregador): `mutacao-lista` e `mutacao` entram no `needs`, no sufixo do nome e na conta final, ambos exigidos em `success`; o agregador segue fora do `needs` da suíte e a regra "pulado ou cancelado falha" se mantém (J11). No PR 1503 os dois jobs passaram e o agregador `bateria` ficou verde.
- `diario.yml:148`: `timeout 900` por spec, rc 124 nomeado e o laço segue, falha fechado se `timeout` faltar; nada de `continue-on-error`. O `$linha` sem aspas é intencional (já tinha `shellcheck disable=SC2086`) e vem de lista gerada pelo próprio job.
- `scripts/jarvis`: validação de `FORGE_LIMPEZA` e `FORGE_LIMPEZA_TETO` antes de abrir o claude; a limpeza usa só `bin/forge-copia` do plugin em `python3 -I`, com `timeout`, e a falha nunca vira o código de saída (`fechar`). `shellcheck scripts/jarvis` limpo.
- `scripts/promover-homolog.py`: o ramo novo trata só `contrato: 0` sem `parecer` como documento anterior ao contrato; o restante segue exigindo `parecer: aprovado`. Sintaxe Python conferida.
- R-MAIN: nenhum workflow novo escreve na `main` nem publica release. R-VERIFY: sem `continue-on-error`, `[skip ci]` ou teste pulado. Versão: `plugin.json` passa de 0.49.8 para 0.49.9 e o `CHANGELOG.md` ganha a entrada.
- CI: PR 1503 (head 1a81eea0), todos os checks concluídos verdes, exceto os que esperam parecer ou rótulo; push do merge 80ee33d4 na develop: `CI` success. Ainda não há PR da branch `melhoria/v049-release-0499b` (sai na E3.1); o `ci:` acima segue o G3.7 pelo CI do merge, a confirmar no PR dos pareceres.
- Ferramentas: `shellcheck` usado; `actionlint` e `zizmor` ausentes (A1).

## Custo e rollback
Repositório público: minutos de runner gratuitos (`R-CUSTO`). O `mutacao` roda uma perna por spec alterada (teto 20 min cada) e uma perna vazia de segundos nos demais PRs. Sem recurso novo pago. Rollback: reverter o PR 1503 e os da leva, ou reimplantar a release 0.49.8; nenhuma migração.
