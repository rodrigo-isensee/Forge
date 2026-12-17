---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-bateria-dispatch-sem-parecer
commit: cbb6ddd38650986464f40346f4fa6ee2248e41f8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 · CI-BATERIA-DISPATCH-SEM-PARECER (PR 1563, E1.2584)

Escopo: o diff `bd671ab8..cbb6ddd3` (2 commits, 6 arquivos, 5 linhas de workflow), o furo AT1 e a decisão sobre a proposta do AT2.

## Sondas

## Parecer
Aprovado. O agregador do `ci.yml` só recebe o nome exato `bateria` (o exigido pelo ruleset da develop) em `pull_request`. Em `workflow_dispatch`, `push` e em qualquer outro evento, ele se chama `bateria (fora de PR)`, nome que nenhum ruleset exige. Isso fecha o AT1, em que o dispatch na própria branch dava um `bateria` verde sem parecer, e cumpre a cláusula do AT1 no RB2 de `docs/security/ataques-mescla-automatica-develop.md` no ponto que o cartão pede.

- Precedência: nas expressões do Actions, `&&` vem antes de `||`, então a nova expressão `ev != pr && ' (fora de PR)' || (verdes) && espera || ''` fica `(fora) || ((verdes) && espera) || ''`. Em PR, o resultado é igual ao de antes. O check do head confirma isso: `bateria (suíte verde, falta parecer)` no run 49877558132.
- Teste `BateriaForaDePrNaoTemONomeExigido`: avalia a própria expressão do arquivo, com `and`/`or` do Python, que têm a mesma precedência. Os casos cobrem 5 eventos fora de PR e 4 resultados por job, e não é um teste que só lê o texto. O regex do `EsperaAmarelaNosWorkflows` aceita o prefixo como opcional e continua avaliando a condição do sufixo.
- Mutantes: `tests/mutantes/v049-ci-bateria-dispatch.json`, com um mutante por troca na única linha de guarda. Rodei localmente e os três morreram em `.github/workflows/ci.yml:873`. O mutante do nome exigido em `tests/mutantes/v049-espera-amarela.json` foi realinhado e está verde no CI (`mutação (specs do diff)`).
- Quem lê o nome `bateria`: `scripts/arvore-testada.py`, `scripts/promover-homolog.py` e o atalho `ci.yml:524` leem só rodadas de PR ou o check mais novo. Agora nenhum deles recebe um `bateria` de dispatch (o atalho do commit só de parecer também deixa de ser enganado). O `bin/forge-fechar` (FECHAR-NUNCA-AUTO) passa a ver o push da homolog como `bateria (fora de PR)`, que tem de estar verde sem ser coberto pelo `bateria` do PR. Essa leitura é mais estrita e é a pretendida.
- Tamanho (H1): 5 linhas de código num comportamento só, dentro do teto. O fragmento do changelog está presente.

AT2, a proposta `branches: [develop, homolog, main]` em `on.pull_request` do `ci.yml` e do `catraca.yml`: **aceita, como item próprio**, fora deste PR.
- Por que item próprio: é outro comportamento (o filtro do gatilho, não o nome do check) e mexe no `catraca.yml`, que é prefixo protegido, com rótulo e envio do dono. Também precisa do seu próprio teste (as duas listas iguais e fixadas) e de um mutante por workflow. Juntar tudo aqui misturaria dois comportamentos no mesmo item (H1).
- Por que fazer: o `bin/forge-fechar:1270-1283` lê os check-runs pelo sha e escolhe a execução de id maior para cada nome. Assim, um 2.º PR com o mesmo head e base `melhoria/*` daria uma `catraca` (ou um `bateria`) mais nova no mesmo sha. O filtro corta isso no gatilho. Custo zero: nos últimos 400 PRs as bases foram só develop (371), homolog (15) e main (14) (`gh pr list --state all --limit 400`).
- Limite: o filtro não substitui o RB2 (check provado pela rodada e pelo PR), que continua sendo o requisito do desenho da mescla automática. Critério de reversão: um PR legítimo com base fora das três passa a precisar de CI.
- Sugestão de cartão ao Jarvis: CI-PR-SO-BASES-DE-INTEGRACAO (devops-engineer; envio do dono pelo escopo `workflow`).

- ci: cbb6ddd38650986464f40346f4fa6ee2248e41f8 verde
  `gh pr checks 1563` no head: todos os checks em pass ou skipping, fora os statuses `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.
