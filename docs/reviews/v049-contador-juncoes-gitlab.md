---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-contador-juncoes-gitlab
commit: 49e360858f29f23c92af9ceca3c65ec3fcd39c59
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1847, código do E1.1799 e E1.1835, cartão CONTADOR-JUNCOES-GITLAB, PR 1439)

Contagem por severidade: 0 bloqueante, 1 recomendado.

## Achados
- A1 (recomendado) bin/forge-contador:19 · O padrão fixa 'develop': com `--ref` de outra branch (homolog), a junção do GitLab não conta e a do GitHub conta. Fora do cartão (a contagem é da develop); vale cartão depois do merge se algum projeto contar outra ref.

## Parecer
Aprovado no 49e36085 (rodada 1, E1.1847). Diff `4a108a57..49e36085`, 4 commits: `bin/forge-contador` (+2 linhas de código, docstring), `bin/forge-testes` (mapa), `tests/test_contador_gitlab.py` (novo, 4 testes), as specs de mutante e o fragmento em `changelog.d/`.

- Escopo: um comportamento só, o do cartão; a contagem por fragmentos e o `--por-dia` intocados. Bem abaixo do teto H1.
- Regra: `JUNCAO_GITLAB` ancorado nas duas pontas, aplicado com `match` só ao assunto da primeira linha (`--first-parent`); não casa texto depois de `'develop'`, nem `'develop-velha'` ou `'main'`. Junção de dentro do ramo não conta de novo (teste próprio).
- Testes: repositório git real em pasta temporária, ambiente limpo (sem `GIT_*` e `PYTHON*`, config global e de sistema em /dev/null) e Python com `-I`; afirmam a linha inteira do stdout. `tests.test_contador_gitlab` 4 OK no 49e36085.
- Guardas do diff: 2 linhas (o padrão em `bin/forge-contador:19` e a condição da soma em `bin/forge-contador:103`), 3 mutantes em `tests/mutantes/v049-contador-juncoes-gitlab.json` (sem a junção do GitLab na soma, qualquer branch de destino, sem a âncora final) e o mutante da soma em `tests/mutantes/v0480-contador-versao-4.json` realinhado ao texto novo. `forge-mutante` no 49e36085: os 4 morreram; `--cobertura --base 4a108a57` dá a linha 103 coberta e `--conferir` acha os trechos no lugar.
- Mapa do `forge-testes`: o `test_contador_gitlab` entra na linha do `bin/forge-contador`.
- R-NEUTRO: nada de projeto; o PR cita só o GitLab como plataforma.
- Commits: Conventional Commits em português; critério de reversão no corpo do PR.

- ci: 49e360858f29f23c92af9ceca3c65ec3fcd39c59 verde
