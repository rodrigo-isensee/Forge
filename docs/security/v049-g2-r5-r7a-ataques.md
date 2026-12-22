---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r5-r7a-ataques
commit: 327f47cf08ac337a1df308bc9a1009ce95f7b3bb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (PR 1644, ataques antes do código dos cortes R5, R6 e R7a do G2, E1.3261)

1.ª rodada, head 327f47cf. O PR só traz documentos: `docs/security/ameacas/v049-g2-r5-r7a.md` (99 linhas) e o fragmento `changelog.d/v049-g2-r5-r7a-ataques.md`. Nenhum código, workflow, hook ou dependência.

- ci: 327f47cf08ac337a1df308bc9a1009ce95f7b3bb verde

CI do head lido nos check-runs do sha: suíte 1 a 10, bateria (passos, pareceres, verificações longas, python 3.14, suíte verde), instalação, mutação (lista e diff), teto de pulados, catraca e catraca (conferência), todos success.

**Citações.** Conferidas linha a linha. As de `bin/forge-fechar` (`:143`, `:351`, `:1346`, `:1776-1777`, `:1800`, `:1825-1829`, `:1859`, `:2820-2821`, `:3027`), `bin/forge_pareceres.py` (`:168`, `:171`, `:173-175`) e `hooks/parecer.py:916-918` batem no head. As de `bin/forge-check` (`:1718`, `:1867`, `:2225-2244`, `:5084-5121`, `:12306-12307`, `:13792`, `:14233`, `:14237`) batem na base declarada (`develop` 1d6dff5bb, ancestral do head). No head elas andaram, porque o merge da develop trouxe +72/-13 linhas em `bin/forge-check`. O documento declara a base, então isso não é defeito, mas o autor dos cortes precisa achar de novo as linhas na base dele. Os testes citados que já existem estão em `tests/test_forge_pareceres.py:1665-1706` e `tests/test_forge_mutante.py:2029`. Os `test_p2_*` e `test_p4_*` são os nomes do desenho para os cortes. O desenho citado fica em `staging/`, fora do repositório, como no modelo irmão `v049-g2-parecer-status-v0.md`.

**Sondas reproduzidas** (scratchpad, `gh` e `forge-check` falsos, sem rede):
- S1: `FecharAgregado` com `agregar_rc` = 3 dá `rc= 1 | merge= ''` e "parou no passo 3b". Bate.
- S2 e S3: `pr_aberto` com o `gh` falso. A recusa "o commit bbbbbbb não é o head do PR #7 (aaaaaaa)" sai para o head diferente, para o fork e para a URL de outro repositório. Bate.
- S4: em bash com `set -euo pipefail`, (a) sai com 3, (b) segue e sai com 0, (d) segue. Bate.
- A mesma sonda de S3 com dois PRs abertos e com o `gh` ilegível dá recusas **diferentes** ("2 PR aberto(s)", "sem resposta legível"). Elas vêm de `:143` e `:166-167`, antes da conferência do head. Daí o A1.

As mitigações seguem coerentes com M18.1, M13.1, M16.1, M11.1, M9.3 e C0-1/C0-2 do modelo de base. Também batem com a PQ do K-156 (R5.5) e com a falha fechada do `|| die` hoje. Conferi que nenhum outro caminho de `parecer agregar` já devolve rc 3: o único `return 3` de `bin/forge-check` é o do `repo_de_codigo`, usado só por `parecer delta` e `brief gerar`. Então o "só o 3 exato espera" do R7a.6 se sustenta.

## Gatilhos
Gatilhos: controles-do-forge (leitura de `forge-check pr`, `parecer agregar`, passo 3b e `--laco` do `forge-fechar`, hook `parecer`), autorizacao (quem faz contar um parecer aprovado)

## Achados
- A1 (recomendado) docs/security/ameacas/v049-g2-r5-r7a.md:24 · R5.1 diz que dois PRs abertos e gh ilegível são engolidos pela recusa de head (conferências que "nem chegam a rodar"); a sonda mostra recusas próprias antes do :168. Corrigir o motivo; as sondas (c) e (d) ficam. não explorável: o esperado já exige rc 1 nos quatro

## Sondas

## Detalhe dos achados
A1. Evidência: `bin/forge_pareceres.py:143` (o `gh` ilegível vira Recusa) e `:166-167` (mais de um PR vira Recusa) rodam antes de `:168`. Caminho de ataque: nenhum. O esperado de R5.1 manda as quatro variantes reprovarem com rc 1, e o mutante R5 (c) ("toda `Recusa` vira aviso") as cobre. O erro está só no motivo. Ele pode levar o autor a achar que um tipo `HeadAFrente` levantado depois de `:175` já resolve (c) e (d) pela ordem, quando elas dependem de o corte não capturar `Recusa` genérica. Severidade: baixa (texto). Correção mínima: em R5.1, dizer que (a) e (b) são engolidas pela ordem e que (c) e (d) são regressão contra a captura genérica. Esforço P. Dono: o autor do modelo (security-engineer, E1.3162).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, as sondas S1 a S4 refeitas no scratchpad e os check-runs do head. Faltam no PATH gitleaks, semgrep, zizmor, actionlint e osv-scanner (lacuna). O PR só traz documentos, sem segredo, dependência nem workflow.
