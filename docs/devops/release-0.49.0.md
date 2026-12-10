---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.0
branch: melhoria/v049-release-0490
commit: 7d0f2660dd60460e2dee6267190198d778d026bd
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-05
---
# Parecer de devops: marca da 0.49.0 e leva inteira contra a main (PR 1225, E1.507)

Escopo: `git diff origin/main...7d0f2660` em `.github/`, `scripts/`, `templates/projeto/.github`, Dockerfile, compose e IaC. Dockerfile, compose, IaC, `ci.yml`, `diario.yml` e `dependabot.yml` não mudaram na leva. Mudaram: um workflow (`catraca.yml`) e cinco scripts.

## Marca
- `plugin.json` 0.49.0 e `CHANGELOG.md` com `## [0.49.0] - 2026-12-05`; `[Não publicado]` vazio e `changelog.d/` só com o README. Bate.
- CI do PR em `7d0f2660`: run 47530288304, success (bateria e instalação python 3.14). Os commits posteriores da branch (até `cec59170`) só acrescentam `docs/qa` e `docs/reviews`.

## Workflows
- `.github/workflows/catraca.yml` (E1.385): o job `conferencia` ganha a saída `tentativa` (`github.run_attempt`) e o agregador exige que a tentativa da conferência seja a do agregador; o rerun só do agregador deixa de repor o verde antigo. Entrada por `env:`, sem interpolação em `run:`, sem permissão nova, sem segredo novo, sem ação nova. Falha fechada e sem `continue-on-error`. Aprovado.
- Aviso novo no passo de regras (catraca vermelho de rodada substituída) só escreve em `GITHUB_STEP_SUMMARY`; não muda o veredito.
- Custo (`R-CUSTO`): o rerun passa a pedir a rodada inteira, não só o agregador; é o custo certo de não aceitar verde velho, dentro da franquia.

## Scripts de instalação e de ambiente
- `scripts/preparar-estacao.sh` e `scripts/jarvis-forge`: só texto de aviso (reabrir com `export GH_TOKEN="$(gh auth token)"`). Aspas conferidas, o `$` escapado nas mensagens do `jarvis-forge`. `shellcheck` limpo nos dois. O token não é lido nem gravado, só ensinado ao usuário; a conta é a do bot com Write e sem Admin (ADR 0009).
- `scripts/suite-paralela.py` e `scripts/suite-partes.py`: o número de processos passa a respeitar a folga do cgroup (4 GB por processo); `FORGE_SUITE_PROCS` continua mandando. Reduz o risco de derrubar o contêiner. `py_compile` ok.
- `scripts/promover-homolog.py`: `--conferir-ref` junta os problemas de CHANGELOG e roda cada conferência como passo isolado; toda saída de passo conta falha e nenhuma sai com 0, então não afrouxa o portão (conferir o teste fica com o `qa-engineer`).

## Claude Code fixado (2.1.296) × aviso de bin/ (2.1.337)
Não, a versão fixada deixa de provar o aviso. Evidência:
- Local, `claude plugin validate . --strict` na versão 2.1.337 sobre uma cópia limpa do head: `Validating plugin: .../bin` e `⚠ bin: claude.ai refuses a plugin with files in its bin/ folder`.
- CI, run 47530288304 com `2.1.296 (Claude Code)`: o log mostra só `Validating marketplace manifest` e `✔ Validation passed`; sem o aviso de bin/. Ele não aparece lá, e `--strict` não o pega.
- Não consegui reproduzir a 2.1.296 localmente (sem o instalador de pacotes da linguagem na estação), então a comparação é a do log do CI contra a saída da 2.1.337. O `bin/` com arquivos é desenho do Forge (ADR 0001, `bin/forge-init` no PATH do plugin), então o aviso é esperado e, ao subir a versão fixada, o job ficaria vermelho sem defeito do código.
- Consequência: o CI não avisa o dia em que a versão nova passar a recusar `bin/`; a defasagem só aparece quando alguém sobe o pino.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:417 · a 2.1.296 fixada no `ci.yml` (linhas 417 e 586) e no `diario.yml:82` não emite o aviso de bin/ da 2.1.337; subir o pino pede decidir antes: aceitar o aviso (ADR) ou mudar a validação. Cartão após o merge.
- A2 (recomendado) scripts/preparar-estacao.sh:1 · `actionlint` ausente nesta estação (`zizmor` também não está no PATH); o `catraca.yml` foi lido à mão, sem a ferramenta. Quem instala é `scripts/preparar-estacao.sh`.
