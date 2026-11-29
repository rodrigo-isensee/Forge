---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.1
branch: melhoria/marca-0.48.1-anexo-972
commit: aa35164c7daa9e182070876acd3a98c82c07a31b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: a leva da 0.48.1 contra a main, revalidação no anexo (release-0.48.1 E2.9)

Gatilhos: `bin/forge-check` (#978), `tests/catraca.py` (#990), `tests/config.json` e `agents/jarvis.md` (#972), `hooks/pesado.py` (#993), `bin/forge-vigiar-ci` (#991). Cada um tem parecer de segurança `aprovado` no próprio PR (`docs/security/v048-jarvis-descricao-rotulo.md`, `v048-semaforo-livre.md`, `v048-pr-pareceres-da-branch.md`, `v048-o1-espera-pendente.md`, `v048-vigiar-ci.md`).

## Delta lido
A rodada anterior (E2.2, `commit: 78bc9200` na branch `melhoria/marca-0.48.1`) fica no git da develop e continua valendo. O `forge-check parecer delta` não mede este delta: ele responde `commit "78bc9200…" não existe`, porque a marca entrou por squash (#989, `1f9ed13c`). Por isso li o delta à mão, em duas partes.
- **O que entrou na develop depois da marca:** `git log --first-parent 1f9ed13c..62d6f42f` mostra só os cinco PRs, #972, #993, #978, #990 e #991, nada além deles. Nas linhas acrescentadas fora de `docs/` e `tests/mutantes/`, busquei chamada de API paga, `claude -p`, `curl`, `wget`, `urlopen`, `secrets`, padrões de token, `shell=True`, `eval(` e `pull_request_target`. A busca não acha nada. `.github/`, `hooks/hooks.json` e `docs/regras/` não mudam.
- **Este PR (`62d6f42f..aa35164c`):** só `CHANGELOG.md` (+5) e os cinco fragmentos apagados. Cada linha nova da seção [0.48.1] é igual, byte a byte, ao fragmento apagado e entra na subseção dele. `bin/forge-changelog conferir-release` dá `ok: changelog.d/ sem fragmentos pendentes`. Nenhum código, versão nem controle muda.

## Regras afrouxadas registradas para o PR da main
Cruzei título, rótulos e arquivos de cada PR com `VIGIADOS_DO_ROTULO` (`tests/catraca.py:1421`, com `PROTEGIDOS` em `:48-50`):
- **#972:** toca `tests/config.json`, mas só para acrescentar invariantes e sem remover nenhuma. O afrouxamento real fica no texto do Jarvis: ele passa a escrever a descrição do PR e a renovar o rótulo, o que vale só com uma decisão do dono que cite o head. O PR leva a marca `[afrouxa-regra: decisão do dono 28/11 11:47 B]` no título e não tem rótulo. A descrição do #994 o registra assim.
- **#978:** toca `bin/forge-check`, tem o rótulo `afrouxa-regra` e não nomeia regra no título. A descrição o registra assim.
- **#990:** toca `tests/catraca.py`, com marca `R-CONFORMIDADE` e rótulo. O vermelho vira espera (rc 3), mas o check pendente continua barrando o merge, e custo, falha do git e as outras violações seguem vermelhos. A descrição o registra.
- **#991 e #993:** não tocam arquivo vigiado e não afrouxam nada.

O título do #994 traz `[afrouxa-regra: decisão do dono 28/11 11:47 B; R-CONFORMIDADE]`, e a seção "Regras afrouxadas pelos PRs anexados" lista os três PRs com o motivo. Nada afrouxado fica sem registro. O G1 (git fora do sandbox, E14.184) segue como na rodada anterior. O delta não o amplia, porque o `bin/forge-check` do #978 já tem o parecer de segurança aprovado do próprio PR.

## CI do Revisar-sha
`aa35164c`: os runs 46244665271 (Catraca) e 46244575683 (CI) terminaram em `success`, e `forge-vigiar-ci 994` dá `fim=verde`.

## Riscos aceitos e ferramentas
Não há risco aceito. Usei leitura estática, os diffs, a busca de custo e de segredos por padrões, e os rótulos e a timeline lidos pelo GitHub. Não estão no PATH: `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy`. Registro isso como lacuna e não instalei nada.
