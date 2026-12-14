---
tipo: review
contrato: 1
pedido: release-0.49.8
branch: melhoria/v049-release-0498c
commit: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: release-0.49.8

Etapa E2.6: revalidação por delta do review da leva da 0.49.8 no head novo da marca (c5e93e88, PR 1482), para a promoção refeita a partir da `develop` atual (DECISÃO DO DONO de 14/12 10:39). O parecer anterior (E2.1, aprovado no cd68a8f9, branch `melhoria/v049-release-0498b`, juntado pelo #1452) vale para `origin/main..cd68a8f9`; aqui só o delta `cd68a8f9..c5e93e88`: a `develop` até 106623e7 e o anexo do changelog. Sem suíte local (`R-REVIEW`, PARECER-LE-O-CI).

- ci: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2 verde

Run 49300553260 (`CI`, pull_request) com todos os jobs em success, `instalação (python 3.14)` e as 10 partes da suíte inclusas; `Catraca` 49300552985 em success.

## Delta lido
- `forge-check parecer delta docs/reviews/release-0.49.8.md`: intervalo cd68a8f9..c5e93e88, escopo sem o que veio da base, no domínio só `CHANGELOG.md` (o anexo).
- O que veio da base, lido pelo brief: `git log --first-parent cd68a8f9..106623e7`, 25 junções: #1452 (pareceres da E2.1), #1451, #1459, #1450, #1455, #1461, #1456, #1464, #1465, #1457, #1463, #1466, #1467, #1458, #1469, #1468, #1471, #1472, #1474, #1475, #1476, #1477, #1479, #1454, #1460. Fora dos pareceres e testes, 18 arquivos, +270 -63; de controle: `.github/workflows/ci.yml` (#1454), `bin/forge-mutante` (#1450, #1477), `bin/forge-testes` (#1460, #1461), `bin/forge-fechar` (#1451, #1479), `bin/forge-abrir-pr` (#1457), `bin/forge_tamanho.py` (#1476), `bin/forge-ritmo` (#1475), `bin/forge-contador` (#1458), `bin/forge_erros.py` (#1456).

Ferramentas no c5e93e88 (citadas, não refeitas à mão):
- `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0.
- `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.7 | versão da release: 0.49.8", rc=0.
- `bin/forge-changelog conferir --base origin/main`: "arquivos da fábrica alterados: 164 | versão base: 0.49.7 | versão do PR: 0.49.8".
- `bin/forge-mutante --conferir --base cd68a8f9`: "conferidas: o trecho de cada spec do diff está no lugar" (31 specs do delta), rc=0.
- `git diff --check cd68a8f9 c5e93e88`: limpo.

## O anexo (c5e93e88)
Só `CHANGELOG.md` (+24) e 24 fragmentos de `changelog.d/` apagados; `changelog.d/` fica só com o `README.md`. As 24 linhas acrescidas à seção `[0.49.8]` são, texto a texto, as dos 24 fragmentos apagados (comparadas ordenadas: iguais), uma por PR do delta fora o #1452, que é só parecer. Versão sem mudança nos dois manifestos (diff vazio em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`). Sem código.

## Interações no delta
- Os achados A1 e A2 da E2.1 foram resolvidos pelo #1455: `docs/adr/0019-parecer-como-status.md:42` cita a worktree do clone liberado (#1443) e `skills/briefs-e-conferencia/envio-de-parecer.md:8` troca a recusa do clone pela autoria no clone da área e na worktree dele. O #1465 muda a mesma linha da skill (cópia pelo Write, nunca `cp`, em chamada própria); o texto final traz as duas mudanças sem contradição.
- #1450 e #1477 em `bin/forge-mutante`: trechos disjuntos (`desencontros_da_spec` e `conferir` contra `rodar` e `provar`).
- #1460 e #1461 em `bin/forge-testes`: o #1460 mexe em `planejar` e `planejar_afetados` (classes de varredura), o #1461 em `comando_dirigido` e na carga dirigida; sem sobreposição.
- #1451, #1466 e #1474: o aviso de controle do `--promover --dry-run` e o guia `docs/fechamento-integrador.md` dizem a mesma coisa; o #1479 só acrescenta a linha `registro:` no passo 6. Nada alcança `homolog` nem `main` sem o dono (`R-MAIN`).
- #1463 e #1467: a linha `- ci: <sha40> verde via <sha40>` nas skills e nos modelos de parecer tem a mesma forma, a que o `forge-check pr` lê.
- #1457: o `forge-abrir-pr` abre em rascunho quando a única recusa local da catraca é teste apagado ou renomeado; a catraca do CI segue exigindo o rótulo do dono para o merge. Relaxa só o pré-check local, não a regra; sem rótulo, como o PR declara.

## O #1454 (ci.yml protegido)
Com 250 commits ou mais, o passo "Publicações do PR" do job `bateria (pareceres)` passa a ler a lista pelo git (`HEAD^1..HEAD^2` do commit de integração, checkout com `fetch-depth: 0`) em vez de falhar sempre. A falha fechada fica: segundo pai diferente do `HEAD_SHA` do evento, `rev-list` com erro, lista fora da forma, abaixo de 250 (menor que a da API) ou acima de 1000. O teto de leituras de statuses sobe de 300 para 1000 por execução; estourar o limite do token derruba o passo (fechado), como o comentário A6 registra. Mutantes PA-M5 a PA-M9 (as cinco guardas novas) rodados à mão, porque o `forge-mutante` recusou por carga ("load1/nproc 1.00 no teto 0.75", nada executado): troca do `de` pelo `para` em `.github/workflows/ci.yml`, teste declarado, restauração; controle verde e mutante morto nos cinco, árvore limpa depois. Parecer de pipeline é do `devops-engineer` (E2.8), citado sem refazer.

## Regras afrouxadas (tabela do PR #1449 acrescida do #1454, para o PR da `main`)
Catorze PRs com o rótulo `afrouxa-regra`; afrouxamento real só no #1417 e no #1444. No delta, só o #1454 tem o rótulo (conferido com `gh pr view` nos 25).

| PR | Arquivo de controle tocado | Afrouxamento |
|---|---|---|
| #1417 | `bin/forge-check`, `bin/forge-testes`, `hooks/conformidade.py`, ADR 0019 | **real, ADR 0019** (título `[afrouxa-regra: ADR 0019]`): autoria do parecer gravado em clone da área, pela DECISÃO DO DONO da D-4 |
| #1444 | `tests/catraca.py` | **real, R-CONFORMIDADE e R-QA** (título): reverte o #1432 pela DECISÃO DO DONO de 13/12 13:49; somado ao #1432, a catraca fica como na 0.49.7 |
| #1432 | `tests/catraca.py` | nenhum: acrescentava condição ao portão; revertido pelo #1444 |
| #1443 | `hooks/conformidade.py`, `bin/forge-testes` | estende o caminho do #1417 à worktree do clone liberado, com as mesmas travas |
| #1430 | `bin/forge-check`, `bin/forge-testes` | nenhum declarado: a forma antiga decide o escopo pelo brief selado e reprova o que está fora dele |
| #1440 | `bin/forge-check`, `bin/forge-testes` | nenhum: acrescenta reprovação a brief com `Sobre:` inválido |
| #1441 | `hooks/conformidade.py`, `bin/forge-testes` | nenhum: a releitura passa a ver a substituição atrás de aspa literal |
| #1442 | `bin/forge-changelog`, `bin/forge_pareceres.py`, `bin/forge-testes` | nenhum: refatoração |
| #1434 | `bin/forge-check`, `bin/forge-testes` | nenhum: o `--brief` sem selo passa a reprovar |
| #1433 | `.github/workflows/diario.yml` | nenhum: matriz de 3 partes |
| #1431 | `.github/workflows/ci.yml` | nenhum: `PR_NUMBER` no env |
| #1423 | `bin/forge_tamanho.py` | nenhum: recusa o item com ponto no fim |
| #1422 | `.github/workflows/ci.yml` | nenhum: `apt-get update` só das fontes do Ubuntu |
| #1454 | `.github/workflows/ci.yml` | nenhum real: rótulo pelo arquivo protegido (pergunta ao dono de 14/12 07:58); o PR de 250 commits ou mais deixa de falhar sempre e passa a ler a lista pelo git, com falha fechada (segundo pai, 250 a 1000, erro do git) |

## Achados
- A1 (recomendado) CHANGELOG.md:29 · A entrada do #1458 termina em "para fora: (v049 E1.1988)." com dois-pontos sobrando, vindo do fragmento. Sugestão: tirar o ":" na marca seguinte ou no PR da main, sem mudar a versão.

## Parecer
Aprovado no c5e93e88. O delta é coerente: o anexo leva à `[0.49.8]` exatamente os 24 fragmentos da `develop` até o #1460, sem mudar a versão; os PRs que tocam o mesmo arquivo de controle não se sobrepõem; os dois achados da E2.1 foram resolvidos pelo #1455; o #1454 troca uma falha sempre fechada por uma leitura com as mesmas travas, e as cinco guardas novas matam o mutante. A tabela acima, com o #1454, vai ao PR `homolog` → `main` (E3.1). O A1 é texto, sem defeito de comportamento: recomendado, vira cartão depois do merge (`R-REVIEW`).
