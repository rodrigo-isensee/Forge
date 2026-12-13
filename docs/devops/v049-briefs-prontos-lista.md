---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-briefs-prontos-lista
commit: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-11
---
# Review de devops: v049 (PR 1398, lista de briefs prontos, E1.1532)

- ci: 07ad30f2484abd91fc3a877e69cc5e59302eb7e6 verde

## Achados

## Detalhes
Aprovado. O PR é de classe C só pelo gatilho de `bin/forge-testes` (sensível da catraca); não toca `.github/`, `Dockerfile*`, `compose*` nem IaC.

- Mapa: a única mudança em `bin/forge-testes:178` é `test_forge_estado_briefs` dentro da tupla `FORGE_CHECK`, com comentário. O módulo `bin/forge_estado.py` não tem regra própria no MAPA, e `forge-testes --listar bin/forge_estado.py tests/test_forge_estado_briefs.py` o leva ao plano dirigido, que inclui o teste novo e não cai na suíte inteira local. No CI do PR a suíte inteira roda por desenho (10 partes) e inclui o teste; o teste não sai do mapa.
- CI e workflows: `git diff origin/develop...HEAD -- .github scripts` vazio. Nenhum custo novo (`R-CUSTO`), nenhum passo de pipeline mudou, sem `continue-on-error` nem teste pulado (`R-VERIFY`).
- Gravação: `lista_de_briefs` deriva o caminho de `vigia().lista_de_prs(raiz)` (pasta de estado da máquina, ao lado de `agentes.json`); `gravar_briefs_prontos` não grava sem a pasta, é atômica, modo 0600 e limitada a `TETO_DOS_BRIEFS` (64); erro de escrita é calado por `gravar_privado`. Nada vai ao repositório nem à rede.
- CI do head: `gh pr checks 1398` no head atual (c9e0eecc, que só acrescenta pareceres em docs/reviews, docs/qa e docs/security) tem tudo verde; `gh run list` mostra CI, Catraca e Obsoletas com sucesso também no 7bb3f7e8. Suíte e mutação não foram rodadas aqui.
- Ferramentas: `actionlint` e `zizmor` não se aplicam (sem workflow no diff).

## Revalidação (head 07ad30f2)
O PR recebeu o merge da develop (E1.1587). Delta revisado: só `bin/forge-testes` mudou desde o 7bb3f7e8 (a linha `test_forge_estado_briefs` no MAPA `FORGE_CHECK` segue lá, com o comentário); `.github/`, `Dockerfile*`, `compose*` sem diferença. `forge-testes --listar bin/forge_estado.py tests/test_forge_estado_briefs.py` ainda cai no plano dirigido com o teste novo, sem a suíte inteira local. CI do run no 07ad30f2: tudo verde, suítes 1 a 10 inclusas, fora `bateria (espera parecer)`, que espera este parecer. O head do PR (f5a36c2e) só acrescenta o parecer de QA. Suíte e mutação não foram rodadas aqui.

## Custo e rollback
Zero minuto novo além da suíte já existente. Volta: reverter o commit; a `briefs-prontos.json` na pasta de estado é só apoio de aviso e pode ser apagada sem efeito.
