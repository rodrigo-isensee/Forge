---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-ci-validate-pino
commit: b6b0d86ee64dd08bf0c57e7a958867163a6b5a70
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-05
---
# Parecer de devops: v049, CI-VALIDATE-PINO-ESCONDE-AVISO (E1.539)

Gatilho: mudança em `.github/workflows/ci.yml` (passo de instalação e passo `claude plugin validate --strict` do job de passos). Autor e revisor são o mesmo papel: a confirmação por outra instância do devops-engineer (D-ETAPAS-INST) fica para o tech-lead pedir antes do merge.

- ci: pendente (o CI roda no PR; a suíte completa só lá)

## Decisão: subir o pino, aceitar só o aviso conhecido
- Reprodução: `scripts/validar-plugin.sh` com o Claude Code 2.1.337 falha em `--strict` com um único aviso, `bin: claude.ai refuses a plugin with files in its bin/ folder`. O `ci.yml` fixava a 2.1.296, que não emite o aviso (run 47530288304 do parecer da 0.49.0), então o CI ficava verde onde o time via vermelho.
- Corrigir o aviso não cabe: `bin/` com arquivos é o desenho do Forge (ADR 0001, `bin/forge-init` no PATH do plugin); mover 56 arquivos quebra todos os projetos e sai do escopo da etapa. Por isso a saída é subir o pino da validação para 2.1.337 e aceitar esse aviso, e só ele.
- Passo novo: roda `--strict`, imprime a saída inteira no log e aceita o rc 1 (e só ele) se houver exatamente `⚠ Found 1 warning:`, com o aviso de bin/ na terceira linha do bloco (logo após o cabeçalho), nenhum `Found N errors`/`warnings` e a última linha for a falha do `--strict`. Nesse caso emite `::warning` (anotação visível). Outro aviso, erro real ou saída inesperada reprova com o rc original.
- A instalação do e2e (3.14) continua na 2.1.296 de propósito: uma troca por vez, e o e2e não valida plugin. `diario.yml` idem. Fica como recomendado (A1).
- Sem `continue-on-error`, `[skip ci]` ou teste pulado (`R-VERIFY`). Sem custo novo: mesmo número de runs e passos (`R-CUSTO`). Nada altera proteção, ruleset ou segredo (`R-CONFORMIDADE`).

## Conferência
- `permissions`, SHAs de ações, `timeout-minutes` e `concurrency` do job não mudaram. O passo usa só `$RUNNER_TEMP` e nenhuma entrada não confiável.
- `tests/test_ci_validate_pino.py` (12 testes; o subprocesso recebe só o PATH, o RUNNER_TEMP e o locale) roda o `run:` real do passo com um `claude` falso; sem o conserto, 2 falham (pino e aviso aceito). `InstalacaoDoCliTest` segue verde. Spec `tests/mutantes/v049-ci-validate-pino.json` (8 mutantes, um por linha de guarda do passo e o pino; todos morrem); M2 e M4 da spec do v047 passaram a citar 2.1.337 para continuar casando.
- Afrouxa regra: o passo passa a aceitar um aviso que o `--strict` reprovava; avisar o tech-lead sobre o rótulo `afrouxa-regra` do dono, se a catraca o pedir.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:417 · e2e e `diario.yml:82` seguem na 2.1.296; alinhar numa entrega própria.
- A2 (recomendado) scripts/validar-plugin.sh:22 · o script local ainda falha com a 2.1.337 pelo mesmo aviso (só o CI aceita); dar a ele a mesma tolerância.
- A3 (recomendado) scripts/preparar-estacao.sh:82 · `actionlint` e `zizmor` ausentes na estação; `ci.yml` lido à mão e com `shellcheck` fora do YAML. Quem instala é `scripts/preparar-estacao.sh`.

## Provas
- `python3 -m unittest tests.test_ci_validate_pino tests.test_ci_local.InstalacaoDoCliTest`: 8 testes OK; sem o conserto, 2 falhas.
- Saída real da 2.1.337 (cópia limpa do head) alimentada ao passo: rc 0 com a anotação.
