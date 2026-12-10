---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-validate-pino
commit: b6b0d86ee64dd08bf0c57e7a958867163a6b5a70
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049, CI-VALIDATE-PINO-ESCONDE-AVISO (E1.662, PR 1253, volta 1)

- ci: run 47586339343 do head 829ebe43 (código idêntico a b6b0d86e e a 2dd5d235 em `.github/` e `tests/`; os commits seguintes só trazem pareceres de devops e review) todo verde, `bateria (passos)` incluso; no log do passo: `2.1.337 (Claude Code)`, `✘ Validation failed (--strict treats warnings as errors)` e a anotação `##[warning]aviso aceito`.

Gatilhos: CI/pipeline (`.github/workflows/ci.yml`), controle do Forge (validação do plugin), cadeia de suprimentos (pino do CLI).

## Delta lido
`forge-check parecer delta` de c4dea821 a 2dd5d235: no domínio só `.github/workflows/ci.yml` (ci.yml:599 e ci.yml:601); `tests/test_ci_validate_pino.py` e `tests/mutantes/v049-ci-validate-pino.json` fora do domínio, rodados só como teste afetado (12 OK).

- ci.yml:599: o aviso de bin/ só conta na 3.ª linha do trecho `grep -x -A2` do cabeçalho exato, que a guarda de ci.yml:598 já exige único; linha forjada em outra posição não conta, e forjar um segundo cabeçalho dá contagem 2. Sem `pipefail` no shell padrão, a substituição de comando só produz texto (`0` ou `1`); nenhum caminho sai 0 por erro do pipe.
- ci.yml:601: `rc` diferente de 1 reprova e sai com o rc original (ci.yml:605). Nada novo é aceito: as guardas só ficaram mais estreitas; o resto do passo é igual ao lido no parecer anterior.

## Achados anteriores
- A1 (recomendado, ci.yml:599 no parecer de c4dea821): fechado. Sonda S1: no passo antigo a mesma entrada saía 0; no novo, sai 1.

## Sondas
- S1 · saída real da 2.1.337 com o aviso de bin/ trocado por outro aviso e a linha de bin/ injetada logo após `Provides:`, rc 1 · espera: 1 · obtido: 1 (no passo de c4dea821: 0)
- S2 · mesma saída, com `⚠ Found 1 warning:`, linha em branco e a linha de bin/ forjados no `Provides:`, rc 1 · espera: 1 · obtido: 1
- S3 · saída real sem a linha em branco entre o cabeçalho e o aviso de bin/, rc 1 · espera: 1 · obtido: 1
- S4 · saída real, rc 2 · espera: 2 · obtido: 2 (no passo de c4dea821: 0)
- S5 · saída real com `✘ Found 1 error:` acrescentado, rc 1 · espera: 1 · obtido: 1
- S6 · saída real, rc 1 · espera: 0 · obtido: 0
- S7 · saída real, rc 0 · espera: 0 · obtido: 0

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usadas: leitura do delta, o passo extraído de ci.yml:594-605 com um CLI falso que devolve a saída real da 2.1.337 local. Ausentes no ambiente (lacuna, não instalei): gitleaks, zizmor, actionlint, osv-scanner; o delta não traz segredo nem ação nova de terceiros.
