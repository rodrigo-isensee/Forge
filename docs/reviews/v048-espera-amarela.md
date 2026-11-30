---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: c1d832145dc6742423fe70f1ae4c0c89baf6fd7c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (PR 1041, espera amarela pela B2, E14.664)

Delta de a8f90cb3 até c1d83214 (voltas 1 a 3). Não havia parecer de review anterior na branch, então esta é a primeira rodada do tech-lead e lista tudo o que achei no delta. Os achados de desenho do parecer de segurança foram resolvidos: A1 (o `statuses: write` saiu do `ci.yml`), A2 (a guarda sem escrita vale também no `catraca.yml`, `tests/test_espera_amarela.py:170`) e A3 (a guarda de fork e do Dependabot está em `espera.yml:26`). Os 9 itens de fixação estão presos por teste.

## Achados
- A1 (bloqueante) .github/workflows/espera.yml:13 · Só roda em opened/synchronize/reopened, e a Catraca reroda no mesmo head em labeled/unlabeled/edited (catraca.yml:8). Com o rótulo do dono, `catraca` fica verde e o pending `catraca (espera rótulo)` não sai mais: o forge-fechar passo 4 (bin/forge-fechar:2076) não fecha
- A2 (bloqueante) bin/forge-check:2383 · Os status pending de espera passam a valer em todo PR que espera parecer: `gh pr checks` sai 8 com todo o CI verde (S2), o PQ-3 dos briefs (rc=0) fica impossível e CHECKS_FORA_DA_LINHA_DO_CI não conhece os dois contextos
- A3 (recomendado) tests/mutantes/v048-espera-amarela.json:3 · 16 mutantes num arquivo só; passou de 8, o resto vai num `v048-espera-amarela-2.json`. `forge-mutante --cobertura --base a8f90cb3` sai 1 (não coberto: espera.yml, ci.yml, catraca.yml)
- A4 (recomendado) docs/protecao-de-branch.md:31 · O check run verde `catraca (espera rótulo)`, ao lado do status amarelo, contraria o "nunca verde" da ordem do dono de 29/11 21:05. O limite está documentado, mas aceitá-lo cabe ao dono (R-DECISAO): vale levar a ele com a prova do estado real

## Sondas
- S1 · grep -n 'types:' .github/workflows/espera.yml .github/workflows/catraca.yml · espera: a espera dispara nos eventos em que a Catraca reroda no mesmo head · obtido: espera.yml:13 [opened, synchronize, reopened]; catraca.yml:8 [opened, synchronize, reopened, labeled, unlabeled, edited]
- S2 · gh pr checks 1041 (head c1d83214, todos os check runs pass) · espera: rc=0 com o CI verde · obtido: rc=8, só por `bateria (espera parecer)` e `catraca (espera rótulo)` pending

## Ferramentas citadas
- ci: os check runs do c1d832145dc6742423fe70f1ae4c0c89baf6fd7c estão todos em pass (suíte 1/5 a 5/5, passos, verificações longas, pareceres, instalação, teto de pulados, catraca (conferência), espera em andamento CI e Catraca). O `gh pr checks 1041` sai 8 só pelos dois status pending que o próprio PR cria (A2).
- testes do arquivo mudado e de custo: `python3 -m unittest tests.test_espera_amarela tests.test_ci_workflow tests.test_textos_ci_custo tests.test_ci_local` deu 109 testes OK.
- catraca local (`tests/catraca.py --base 09792e28`): pede o rótulo `afrouxa-regra` por mudança em `.github/workflows/espera.yml`. É o caminho que dispara A1 neste próprio PR.
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-espera-amarela.json` deu E1 a E16 mortos.

## Parecer
Reprovado, por dois defeitos provados. O desenho B2 cumpre o parecer de segurança: escrita só no `espera.yml`, sem checkout, sem `${{` no `run:`, contexto e estado presos por teste e falha da API vermelha. Os commits estão limpos, e o tamanho fica dentro do H1.

**A1 · espera.yml:13 · bloqueia.** O fim da espera do rótulo acontece no mesmo head: o dono aplica o rótulo, a Catraca reroda pelo evento `labeled` e o agregador vira `catraca` verde. O `espera.yml` não dispara nesse evento, então o `pending` gravado antes fica no head para sempre. Com isso, o "só vira verde quando a bateria e a catraca exigidas passarem" do pedido não se cumpre. Pior, o passo 4 do `forge-fechar` não decide com check pendente (`bin/forge-fechar:2076-2088`) e morre em "checks ainda pendentes". Este PR passa por esse caminho, porque a catraca pede o rótulo. O desenho anterior, dentro do `catraca.yml`, rodava no `labeled`, então isto é regressão do delta. O `test_7` (`tests/test_espera_amarela.py:162`) fixa a lista errada.

Sugestão: incluir `labeled, unlabeled, edited` no gatilho, ao menos na perna Catraca. Junto, escolher o run do evento que disparou e não só o último por `created_at`: no começo, o run novo da Catraca pode ainda não existir, e o velho, com a espera verde, regravaria `pending`. Um caminho é exigir `created_at` posterior ao início do run da espera. Faltam também um teste do fluxo do rótulo no mesmo head e um mutante para essa guarda.

**A2 · bin/forge-check:2383 · bloqueia.** Mesclado na `develop`, o `espera.yml` vale para todo PR. Enquanto falta o parecer, `gh pr checks` sai 8 com o CI todo verde. A prova é o próprio head: S2. O PQ-3 que os briefs de review e QA geram ("espera: rc=0") deixa de ser alcançável, e `CHECKS_FORA_DA_LINHA_DO_CI`, a fonte única do texto do brief, não lista `bateria (espera parecer)` nem `catraca (espera rótulo)`.

Sugestão: pôr os dois contextos de espera na lista, ou no texto do PQ-3, como pendentes aceitos, com teste, no mesmo PR ou num item que entre antes deste. O `forge-vigiar-ci` já os tolera (`bin/forge-vigiar-ci:57-61`).

**A3 e A4 · recomendados.** Viram cartão depois do merge. A A4 pede só a palavra do dono sobre o limite já documentado.

Também recomendado, sem linha de arquivo: o corpo do PR 1041 ainda descreve o job `espera-amarela` no `ci.yml` e no `catraca.yml` (seção "Rótulo afrouxa-regra"). Atualize-o para a B2 antes do pedido do rótulo.
