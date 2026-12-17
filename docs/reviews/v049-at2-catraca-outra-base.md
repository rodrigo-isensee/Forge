---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: b4631c85fde0f7dcd43fe0f5e806835257257492
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2644), PR 1573, o check exigido só conta de rodada de PR deste PR (AT2-CATRACA-OUTRA-BASE)

Diff lido: `3137b49d..b4631c85`, do Base-sha ao Revisar-sha. Entram os commits `83217468` (fix) e `27f0d55a` (test). O merge da `origin/develop` (`b4631c85`) não muda o patch.

## Achados
- A1 (bloqueante) bin/forge-fechar:1278 · `pull_requests[]` lista os PRs abertos do mesmo head na hora da leitura (S1), não o que disparou a rodada. A rodada de um 2.º PR da branch (outra base, já fechado) passa a listar só #pr_n/develop e conta. O caso do cartão (CA2, 2.º PR fechado) fica aberto. Igual ao A1 da segurança.
- A2 (recomendado) tests/test_fechar.py:130 · O falso não aplica o `--jq` a rodadas fictícias: só confere o texto do filtro e devolve `suites`. Os mutantes do filtro (bin/forge-fechar:1278) morrem pela forma da chamada, não pelo efeito, e o teste do CA2 parte da premissa errada do A1.
- A3 (recomendado) bin/forge-fechar:1277 · A guarda `[[ pr_n e alvo na forma ]] || die` não tem mutante declarado nem teste do ramo de falha, e o `--cobertura` não a lista. Se ela é inalcançável depois do passo 3, declare o mutante `equivalente` com o motivo. Senão, faça um teste com `pr_n` vazio.

## Sondas
- S1 · gh api 'repos/{owner}/{repo}/actions/runs/50073133414' --jq (pull_requests|length), rodada ci.yml de pull_request do PR 1568, já MERGED · espera: o PR que disparou, se o campo fosse fixo · obtido: 0 (o campo é recalculado na leitura)

## Parecer
Reprovado pelo A1. O cartão AT2-CATRACA-OUTRA-BASE pede que a rodada de outro PR no mesmo sha, inclusive a de um 2.º PR fechado, não prove o exigido (item 1 do checklist). O filtro de `bin/forge-fechar:1278` confia em `pull_requests[]`, e a documentação da API avisa que esse campo não indica necessariamente o PR que disparou a rodada. A S1 reproduz a S1 da segurança: o campo vem recalculado na leitura. A rodada do PR B (outra base, fechado) volta listando o PR A ainda aberto e passa pelo filtro. A sugestão de exigir `length == 1` não basta, porque, com B fechado, a lista tem só A.

A correção cabe à segurança (`docs/security/v049-at2-catraca-outra-base.md`, A1), e eu a sigo sem refazer: no passo 6 com `prova`, ler `commits/<sha>/pulls`, que traz PRs abertos e fechados, e parar se houver qualquer número diferente de `pr_n`. A falha é fechada e trava só o próprio PR. A correção vem com:
- um teste do 2.º PR fechado;
- um mutante que retira a leitura nova;
- o comentário de `bin/forge-fechar:1267-1270` e o fragmento de changelog dizendo o que o filtro prova.

O resto está certo:
- O estreitamento vale só no passo 6. O P6 da promoção e o FECHAR-NUNCA-AUTO seguem lendo todos os check-runs, então o filtro só para o merge, nunca o libera.
- O exigido sem suíte provada sai com a causa (`check sem rodada de PR`) e espera até o prazo.
- A rodada vermelha do PR não é encoberta por um verde de outra suíte, e há teste disso.
- Tamanho: 16 linhas a mais e 4 a menos em `bin/forge-fechar`, abaixo do teto do H1, num comportamento só.
- Há fragmento em `changelog.d/`, e os commits seguem o Conventional Commits em português.

Sondas de forma na API real, só leitura, no head `b4631c85`:
- `actions/runs?head_sha=…&event=pull_request` devolve as rodadas de `ci.yml`, `catraca.yml` e `obsoletas.yml`, todas deste repositório e com `pull_requests = [1573:develop]`. O `check_suite_id` dos check-runs `catraca` e `bateria (python 3.14)` casa com a 5.ª coluna do `--jq`.
- Os contextos exigidos pelos rulesets da `develop` e da `homolog` (`bateria`, `bateria (python 3.14)`, `catraca`) vêm todos de `ci.yml` ou `catraca.yml`. O `bateria` que fica verde depois do parecer vem do rerun do job no mesmo run (`pareceres.yml`), com a mesma suíte.

Mutação: rodei `forge-mutante tests/mutantes/v049-at2-catraca-outra-base.json --base 3137b49d`, e os 7 mutantes morreram, nas linhas 1278, 1289 e 2755 de `bin/forge-fechar`. O `--cobertura` dá as linhas de guarda cobertas, menos a do A3, que ele não lista. Das regras "leitura" que alcançam o diff, conferi o R-REVIEW, itens 11 e 12. O falso do `gh` confere o caminho exato, com regex ancorada, e o A2 é o que sobra do item 12.

- ci: b4631c85fde0f7dcd43fe0f5e806835257257492 verde
Todos os checks do head estão verdes ou pulados, fora `bateria (espera parecer)`, que espera os pareceres.
