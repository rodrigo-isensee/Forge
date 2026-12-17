---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: 5999cc34c37afffc6d6d9c03ed882e4aaab037ed
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049, PR 1573 (E1.2665, revalidação da volta 1, cartão AT2-CATRACA-OUTRA-BASE)

Revalidação por delta (`R-REVIEW`). Li só o que `forge-check parecer delta` devolveu: o intervalo `b4631c85..5999cc34`, sem o que veio da develop. No domínio estão `bin/forge-fechar:1280-1285` (a leitura nova de `commits/<sha>/pulls`) e os testes `tests/test_fechar.py:133-144` (falso das rodadas e dos PRs do sha), `tests/test_fechar_checks_do_head.py:169-228` (8 casos novos) e `tests/test_fechar_auto_merge.py:24`. Fora do domínio ficaram o fragmento de changelog e a spec de mutantes, onde estão os ids renumerados. O merge da develop não traz nada do domínio além do que já está na develop.

## Gatilhos
Gatilhos: controles do Forge (o leitor dos checks exigidos antes do merge na develop), CI e workflow (leitura das rodadas e dos PRs por API)

## Resultado
- **Fecha:** o 2.º PR **aberto** no mesmo sha, de qualquer base. O PR mesclado que entrou no ramo padrão também fecha. A leitura nova falha fechada (`bin/forge-fechar:1284`). Só lê, e o `pr_n` já vem validado (`:1277`). Ela só estreita o exigido. A2 resolvido: o falso roda o `--jq` do script sobre `rodadas.json`, com o `pull_requests[]` (`tests/test_fechar.py:133-135`). O padrão `[]` do falso dos PRs não afrouxa nenhum teste antigo. Os casos com outro PR escrevem `pulls.json`, e o filtro `/check-runs?` dos contadores (`tests/test_fechar_auto_merge.py:24`) só tira deles a leitura nova.
- **Não fecha o CA2:** fica de fora o 2.º PR **fechado sem merge**, que é o caso do cartão (A1). A correção que eu propus no parecer anterior partia de uma premissa errada, e a S1 e a S2 a desmentem. O `commits/<sha>/pulls` não devolve o PR fechado sem merge, mesmo com a branch viva e no mesmo sha. Caminho: o autor abre o PR A (base develop) e depois o PR B, da mesma branch, com base `z`. A catraca de B sai verde. Ele fecha B. No passo 6 do fechamento de A, a rodada de B traz `pull_requests = [A, develop]` e passa em `:1278`, porque o campo é recalculado na leitura (S1 do parecer anterior). O `commits/<sha>/pulls` devolve só A (S1 deste parecer), e `outros` sai vazio. A mudança protegida entra sem o rótulo do dono. Severidade alta (`R-CONFORMIDADE`). O teste do CA2 (`tests/test_fechar_checks_do_head.py:182`) só passa porque o falso devolve o `#9` fechado em `pulls.json`, coisa que a plataforma não faz.
- Suíte: o CI do head `5999cc34` (runs 50138743274 e 50138743285) está todo verde, inclusive a instalação e a mutação da spec do diff. Só `bateria (espera parecer)` aguarda. Localmente rodei `tests/test_fechar_checks_do_head.py`: 26 testes OK.

## Achados
- A1 (bloqueante) bin/forge-fechar:1283 · commits/<sha>/pulls não devolve PR fechado sem merge (S1, S2): o 2.º PR fechado do CA2 escapa e a rodada dele, que lista A, conta. O falso (pulls.json) devolve o fechado, e o teste do CA2 passa sem a plataforma. Ver correção no detalhe.

## Sondas
- S1 · gh api 'repos/{owner}/{repo}/commits/7771d4e6af096e7d9fc029d523e8eddd9c71c3e5/pulls?per_page=100' --jq length (PR 1546, closed sem merge, branch viva no mesmo sha) · espera: 1 (o PR fechado) · obtido: 0
- S2 · gh api 'repos/{owner}/{repo}/commits/5999cc34c37afffc6d6d9c03ed882e4aaab037ed/pulls?per_page=100' (controle, PR aberto) · espera: #1573 (develop, open) · obtido: #1573 (develop, open)
- S3 · gh api 'repos/{owner}/{repo}/pulls?head=rodrigo-isensee:melhoria/v049-repo-codigo-brief&state=all&per_page=100' · espera: o PR fechado com head.sha no sha · obtido: #1546 closed 7771d4e6 develop

## Detalhe dos achados
- **A1.** Evidência: `bin/forge-fechar:1283` lê `commits/$remoto_sha/pulls`, e a S1 mostra que esse endpoint omite o PR fechado sem merge. A S3 mostra que a lista por branch o traz, com o `head.sha` congelado no fechamento. A rodada desse PR (run 49690495026) tem `head_branch` igual à branch dele. Correção mínima, as duas juntas no passo 6 com `prova`:
  1. No filtro das rodadas (`:1278`), exigir `.head_branch == "$ref"`, com `ref` já validado como nome de ref. Assim a rodada de um PR aberto a partir de outra branch, com o mesmo sha copiado, não conta.
  2. Trocar a leitura de `:1283` por `repos/{owner}/{repo}/pulls?head=<dono>:<ref>&state=all&per_page=100`. Recusar se houver número diferente de `pr_n` com `head.sha == remoto_sha`, em qualquer estado. O `<dono>` vem do `owner` do repositório.
  Junto vão o falso de `tests/test_fechar.py:138`, que deve modelar a plataforma (o endpoint por commit sem o fechado, a lista por branch com ele), e o caso do CA2 com B fechado só na lista por branch. Também o comentário de `:1280-1282` e o changelog. Esforço P. Dono: o autor do PR (`devops-engineer`), com o `qa-engineer` no falso. A camada já proposta, `branches:` no `pull_request` dos workflows, continua sendo do dono.
- **A2** (parecer anterior): resolvido em `tests/test_fechar.py:133-135`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As leituras na API foram só de leitura (PRs, rodadas e `commits/<sha>/pulls`), sem abrir PR nem disparar rodada. Faltam no PATH, e não instalei nada: `actionlint`, `zizmor` e `gitleaks`. O delta não toca workflow nem segredo.
