---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-validate-pino
commit: c4dea821315589ce771a494c7338004d33c33e65
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049, CI-VALIDATE-PINO-ESCONDE-AVISO (E1.539, review E1.547)

PR #1253 (rascunho), head 0a9c016f (código em c4dea821; 0a9c016f só acrescenta o parecer de devops). Autor: forge:devops-engineer.

- ci: pendente (run 47544439508 do head 0a9c016f em andamento na abertura do PR); sem CI verde não aprovaria, e os bloqueantes abaixo já reprovam.
- classe: C (`forge-check pr v049`: protegido da catraca `.github/workflows/ci.yml`); review, QA, devops e segurança.

## O que conferi
- Pino: 2.1.337 só na instalação do job de passos (ci.yml:586), antes do passo de validação; o e2e (ci.yml:417) e o `diario.yml:82` seguem na 2.1.296, como o parecer de devops declara (A1 dele, recomendado).
- Passo (ci.yml:593-605): imprime a saída inteira, aceita o rc 1 só com exatamente um `⚠ Found 1 warning:`, uma linha do aviso de bin/, nenhum `Found N errors`/`warnings` e a última linha da falha do `--strict`; emite `::warning`; senão `exit "$rc"`. Sem `continue-on-error`. `shellcheck` do `run:` extraído: limpo.
- Testes: `python3 -m unittest tests.test_ci_validate_pino tests.test_ci_local.InstalacaoDoCliTest` → 8 OK. Com o `ci.yml` da base (d2dd4dd2) e o teste novo, caem 2 dos 7 (pino e aviso aceito), não os 7: os outros 5 guardam a tolerância nova, não o conserto, e só valem pelo mutante de cada guarda (A1, A2).
- Mutantes: os `de` das 4 entradas da spec nova e de M1, M2, M4 do v047 casam uma vez cada no `ci.yml` do head; o ajuste de M2 e M4 do v047 a 2.1.337 está certo. Pelo traçado das cláusulas, M2, M3 e M4 caem nos testes apontados; M1 não (A1). Nenhum mutante rodado localmente (ordem do brief).
- Tamanho: 18 linhas de código (só `.github/` conta; testes, `tests/mutantes/`, docs e fragmento fora), 6 arquivos; dentro do H1.
- Fragmento `changelog.d/v049-ci-validate-pino.md` em "Corrigido", coerente com o diff.
- Rótulo: a catraca da base (`python3 tests/catraca.py --base d2dd4dd2`) acusa "mudança em .github/workflows/ci.yml ... só passa com o rótulo `afrouxa-regra` do dono"; o corpo do devops dizia "sem afrouxamento real". Corrigi o corpo do PR (cópia em /root/.forge-contrib/wt/v049-ci-validate-pino-289-corpo.md) para pedir o rótulo ao dono e pus `[afrouxa-regra]` no título; nenhuma linha DECISÃO DO DONO do v049 cobre a mudança.

## Achados
- A1 (bloqueante) tests/mutantes/v049-ci-validate-pino.json:11 · M1 sobrevive ao teste apontado: na entrada de test_outro_aviso_junto_do_de_bin_reprova o "⚠ Found 2 warnings:" já reprova por ci.yml:600 (S1). Falta teste em que só ci.yml:598 reprove, como dois blocos "⚠ Found 1 warning:" (S2), e M1 apontado a ele.
- A2 (bloqueante) .github/workflows/ci.yml:600 · guardas de ci.yml:597, :600 e :605 sem mutante declarado (um por linha de guarda, R-REVIEW); a de :600 nem tem teste em que só ela reprove: a entrada S3 (aviso de bin/, "✘ Found 1 error:" e a última linha do --strict) serve ao teste.
- A3 (bloqueante) tests/test_ci_validate_pino.py:40 · o subprocesso herda o ambiente inteiro ({**os.environ, ...}): BASH_ENV e o locale da estação entram no bash -c; teste de guarda com subprocesso limpa o ambiente (R-REVIEW, guardas do diff); passe só PATH, RUNNER_TEMP, HOME e LANG.
- A4 (bloqueante) docs/devops/v049-ci-validate-pino.md:31 · A2 e A3 do ## Achados do parecer de devops sem `:<linha>` (linhas 31 e 32): `forge-check pr v049` e `forge-check docs` os reprovam; o devops corrige o próprio parecer.

## Sondas
- S1 · saida_com(AVISO_BIN, "  ❯ agents: algo novo") avaliada cláusula a cláusula · espera: só :598 reprova · obtido: c1=0, c2=1, c3=casa (":600 também reprova"), c4=falha do --strict
- S2 · saida_com(AVISO_BIN) + "⚠ Found 1 warning:" + "  ❯ agents: algo novo" + falha do --strict · espera: só :598 reprova, rc 1 · obtido: c1=2, c2=1, c3=nao, c4=falha do --strict; rodar_passo rc 1
- S3 · saida_com(AVISO_BIN) com "✘ Found 1 error:" antes da última linha · espera: só :600 reprova, rc 1 · obtido: c1=1, c2=1, c3=casa, c4=falha do --strict; rodar_passo rc 1

## Parecer
Reprovado. O conserto está certo e pequeno (pino só na validação, só o aviso de bin/ aceito e visível, sem continue-on-error), mas as guardas novas do passo não estão todas provadas: M1 sobrevive ao teste que a spec aponta (A1), três linhas de guarda não têm mutante (A2), o teste de subprocesso herda o ambiente (A3) e o parecer de devops tem duas linhas de achado fora do formato (A4). Volta ao devops-engineer: um teste com S2 e outro com S3, M1 apontado ao primeiro, mutantes de :597, :600 e :605, ambiente limpo no rodar_passo e as linhas A2/A3 do parecer dele com arquivo:linha. O rótulo `afrouxa-regra` é do dono, depois do último push.
