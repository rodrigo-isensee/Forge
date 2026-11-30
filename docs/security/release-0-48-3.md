---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.3
branch: melhoria/release-0-48-3-pareceres
commit: d2e949a4be52ff1719cafc328c68c3531e11f03a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: release-0.48.3 (leva da 0.48.3 contra a main, E2.4)

Escopo: `git diff origin/main..d2e949a4` (main em 24d716b5, 0.48.2), 227 arquivos, 29 fora de testes e pareceres. São 24 merges de primeiro pai: 1022, 1019, 1011, 1021, 1003, 1025, 1020, 1030, 1034, 1027, 1033, 1024, 1031, 1037, 1015, 1038, 1032, 1036, 1039, 1040, 1042, 1045, 1041 e a marca 1046. Li com olhar independente, sem reabrir item a item. Conferi três coisas. (1) Cada item com gatilho tem parecer de segurança `aprovado` na própria branch, e o `commit:` dele tem a mesma árvore de código do head mesclado: diferem só pareceres, em 22 de 22. O #1038 só muda `docs/hooks.md` e o fragmento, sem gatilho. A marca tem o parecer `docs/security/v048-release-0-48-3.md` (aprovado em fb32b845, PR 1048). (2) Nenhum merge traz código próprio: `git show --cc` vem vazio em 23 deles. O 9c13b849 só junta duas listas de nomes de teste em `bin/forge-testes:168`. (3) A marca só troca as duas `version` para 0.48.3 e junta o `CHANGELOG.md`.

Leitura de segurança da leva:
- **Apertam.** `hooks/conformidade.py:4977`: o subagente grava só na própria cópia de `wt/`, pelo caminho real (#1011). `bin/forge_autorizacao.py` e `bin/forge_tamanho.py` entram em `PROTEGIDOS` (#1019). `hooks/agentes.py:1123`: o lote do git roda com `GIT_NEUTRO` e sem transporte (#1025). `bin/forge-fechar` roda a cópia conferida dos auxiliares (#1034).
- **Afrouxam por decisão do dono** (tabela abaixo). `hooks/conformidade.py:1061-1063`: a lista fechada é `$?` e `$TMPDIR`, a saída vai só a `/dev/null` e `gh api` segue recusado, como a decisão pediu.
- **Workflows.** `.github/workflows/ci.yml:279-292` (#1015) reaproveita a suíte só se valem todas as condições: envio do mesmo repositório para a develop, `synchronize`, diff `ANTES..HEAD` só com pareceres `.md` não lidos por `tests/`, artefato `base-<base>` do próprio run e 6 jobs verdes. Falha fechada. Nenhum `${{` dentro de `run:`.
- **`espera.yml`** é novo e o único com `statuses: write`. Tem guarda de fork e de Dependabot, não faz checkout e só grava os dois contextos não exigidos (residual em A1).
- **Segredos.** Nenhuma linha nova com padrão de segredo, nem `pull_request_target`, `write-all` ou `curl | sh`. `tests/config.json` não muda: nenhuma invariante sai.

Gatilhos: CI/CD (`.github/workflows/ci.yml`, `espera.yml`), hooks (`conformidade`, `agentes`, `pesado`, `vigia`), `PROTEGIDOS` (`tests/catraca.py`, `bin/forge-check`, `bin/forge-fechar`, `bin/forge-testes`), regras com ID (`R-SEGURANCA`, `R-TETO`), portão de merge (checks `bateria` e `catraca`).

## Regras afrouxadas da leva (para o PR da main)
São 9 PRs com `[afrouxa-regra` no título ou com o rótulo. A linha do tempo do GitHub mostra que os 9 rótulos foram postos pela conta dona, a mesma que mescla e que o time usa (ver A2). Os outros 14 itens não têm rótulo nem marca.

| PR | Afrouxa de fato | Decisão do dono |
|---|---|---|
| 1020 | sim: `R-SEGURANCA`, recomendação `não explorável:` sem outra volta vira cartão | 28/11 11:47 C (`v0481.md:259`) |
| 1015 | sim: `ci.yml`, envio só de parecer reaproveita a suíte verde do mesmo código | ordem 29/11 09:15, "sem tirar teste" (`v048.md:1330`) |
| 1032 | sim: a conferência da entrega aceita spec `-N`, fragmento da marca e caso de teste declarado | 29/11 21:29 A (`v048.md:209`) |
| 1036 | sim: `R-CONFORMIDADE`, leitura com `$?`/`$TMPDIR` libera | 24/11 11:19 item 3, "sem gh api" (`v0478.md:1168`); o título cita "27/11" |
| 1040 | sim: `R-TETO`, parte do pesado, que espera e segue sem recusar | 29/11 20:12 1b (`v048.md:201`) |
| 1031 | não: reprovado já respondido fica pendente; o check exigido segue ausente e barrando | ordens 29/11 06:09 e 15:04 (`v048.md:179`, `:194`) |
| 1041 | não: escrita nova só em workflow próprio, presa por teste; `ci.yml` e `catraca.yml` sem escrita | ordem 29/11 21:05 (`v048.md:208`) |
| 1011 | não (aperta; arquivo protegido) | rótulo do time, 29/11 09:05 (`v048.md:189`) |
| 1039 | não (proposta de texto e teste; uma linha no mapa de `bin/forge-testes`) | rótulo do time, 29/11 09:05 (`v048.md:189`) |

## Achados
- A1 (recomendado) .github/workflows/espera.yml:40 · não explorável: o job com statuses: write roda o espera.yml do próprio PR; mudado, gravaria `bateria` com fonte Actions. Hoje barram o bot sem escopo workflow, tests/test_espera_amarela.py e o review. Depois da main, migrar a B1 (workflow_run)
- A2 (recomendado) tests/catraca.py:2016 · não explorável: os 9 rótulos afrouxa-regra vieram da conta que o time também usa, e a promoção homolog→main herda rótulo de PR mesclado (S-16). No PR da main, o dono aplica o rótulo ele mesmo, com a tabela deste parecer no corpo

## Detalhe dos achados
A1. Evidência: `espera.yml:14` (gatilho `pull_request`, que roda o arquivo da branch do PR), `:40` (`statuses: write`) e `:87` (POST). O parecer de desenho (4ca2338d, item b) já tinha registrado esse limite da B2. Caminho: alguém que envia uma branch ao próprio repositório altera o `espera.yml` para gravar o contexto exato `bateria` com `success`. O ruleset fixa a fonte em GitHub Actions (`docs/protecao-de-branch.md:22`), e esse status satisfaria a fonte. Não é explorável pelo time: o token do bot não tem o escopo `workflow`, então mudança em `.github/` só chega pelo dono. A fixação dos 9 itens também deixa o CI do PR vermelho, e o diff passa pelo devops e pela segurança. Severidade baixa. Correção mínima: com a 0.48.3 na `main`, trocar o gatilho por `workflow_run`, que roda a versão da branch padrão (B1 do desenho), e manter a fixação. Esforço P. Dono: `devops-engineer`; o dono do Forge envia o workflow. Vira cartão e não segura a promoção.

A2. Evidência: `tests/catraca.py:2014-2016` (`PROMOCOES` com o par `homolog`→`main`). Linha do tempo dos rótulos: 1011 (29/11 18:02Z), 1020 (19:01Z), 1031 (21:32Z), 1015 (23:27Z), 1032 e 1036 (30/11 00:04Z), 1039 (01:15Z), 1040 (01:32Z) e 1041 (09:17Z), todos da mesma conta. Pela decisão de 29/11 09:05 (`v048.md:189`), esses rótulos são do time na develop. Caminho: a catraca do PR da main aceita o rótulo herdado, sem o do próprio dono. Não é explorável: o merge da `main` é só do dono (`R-MAIN`), e ele vê a lista. É o mesmo A1 da `release-0.48.2`, que segue aberto. Correção mínima, sem código: no PR `homolog`→`main` (E3.1), o dono aplica o rótulo ele mesmo, e o corpo traz a tabela acima, com os 9 PRs e a decisão de cada um. Esforço P. Dono: `tech-lead` (corpo do PR); o rótulo é do dono (`R-DECISAO`).

## Riscos aceitos e ferramentas
Sem riscos aceitos. Revisão estática com git e com leitura pela API do GitHub (rótulos, arquivos, heads e checks). Não executei nem explorei nada. gitleaks, osv-scanner, semgrep, zizmor, actionlint e trivy não estão no PATH. É lacuna registrada; não instalei nada. A busca por padrões de segredo nas linhas novas deu 0. Não rodei a suíte inteira aqui. Ela fica para o CI do PR desta branch. Os checks do head da marca (fb32b845, PR 1046) estão em 18 success e 5 skipped.
