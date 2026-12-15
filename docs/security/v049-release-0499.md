---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-0499
commit: e26ea159fc0d563c79aebafe9170d40539dd80ba
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2277), marca da 0.49.9 (PR 1503)

Revisado na cópia de revisão `forge-copia clone --revisao`, head e26ea159 sobre a base 4239f5ca (merge do #1496), um commit só na branch.

- ci: e26ea159fc0d563c79aebafe9170d40539dd80ba verde

`gh pr checks 1503` no head e26ea159: suíte 10/10, instalação, bateria (passos, pareceres, verificações longas, python 3.14, suíte verde), mutação (lista e specs do diff), teto de pulados, árvore já provada, catraca e catraca (conferência) em pass; só `bateria (espera parecer)` pendente, que espera os pareceres.

## Gatilhos
Gatilhos: nenhum (release: só a marca; nenhum arquivo protegido nem de controle tocado nesta branch).

## O que foi conferido
- Só a marca: `git diff --stat 4239f5ca e26ea159` dá 23 arquivos (28 inserções, 44 remoções): `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e 20 apagados em `changelog.d/`, que fica só com o `README.md`. Nenhum caminho do diff casa com os protegidos da catraca (`tests/catraca.py:48`), com os vigiados do rótulo (`tests/config.json`, `hooks/conformidade.json`, `hooks/hooks.json`) nem com a forma compilada.
- Versões: as duas `"version"` passam de 0.49.8 a 0.49.9 e batem entre si (`.claude-plugin/plugin.json:3`, `dev/.claude-plugin/plugin.json:3`); `main` e `homolog` estão na 0.49.8.
- CHANGELOG: as 21 entradas da seção `[0.49.9] - 2026-12-15` (`CHANGELOG.md:7`) são, texto a texto, as 21 linhas de entrada dos 20 fragmentos apagados (diff ordenado vazio).
- Período: `git log --first-parent ac9fee9e..4239f5ca` (do merge da marca da 0.49.8, #1482, ao corte) dá os 20 merges da tabela do corpo, nenhum já na `main`.

## Regras afrouxadas (tabela do corpo, para o PR da main)
Rótulos lidos com `gh pr view` nos 20 PRs: `afrouxa-regra` só em #1486, #1447, #1491, #1498 e #1496, os cinco da tabela. O "Declarado no PR" de cada linha é a linha `Rótulo:` do corpo do PR. A coluna "Afrouxou de fato" confere com o diff de cada merge:
- #1486 (`bin/forge-check`): fiel. `parecer_publicado_na_volta` é um caminho novo de aceite em `linhas_de_entrega` (`ancorado = ancorado or ...`): na volta sem brief selado novo, o parecer cujo `commit:` é trabalho da branch e cujo sha256 do texto está no registro do `parecer publicar` ancora como o selado, sem superado na pasta nem veredito trocado; o papel autor da volta segue só com o parecer trazido (E50.6). É afrouxamento real de R-REVIEW, como a tabela diz.
- #1496 (`bin/forge-testes`): fiel. `planejar(..., sem_mapa=)` só no ramo dos caminhos pedidos; o plano do diff (`planejar(caminhos)` sem lista) e o `--afetados`, que o pre-push usa, não mudam; o pedido que não é arquivo e o teste apagado seguem na completa. O arquivo não é protegido da catraca; o rótulo foi posto pelo dono (evento `labeled` de 2026-12-15 00:26:55Z).
- #1447 (`.github/workflows/ci.yml`, `bin/forge-check`): fiel, aperta. O agregador `bateria` passa a exigir `success` de `mutacao-lista` e `mutacao`, com `permissions: contents: read` e checkout sem credencial; no `forge-check`, o par `... (*)` exige todas as pernas da família da matriz em pass, e família ausente segue como exigido ausente.
- #1491 (`bin/forge-check`, `tests/catraca.py`): fiel, aperta. Os protegidos ganham o prefixo `bin/forge_check_`; o cache das conferidas é por conteúdo do pedido, numa chamada, e o `--gravar` recusa o lote se uma etapa dele ganhou entrega conferida no meio (K-166). O módulo do cache entrou antes do período.
- #1498 (`.github/workflows/diario.yml`): fiel, aperta. `timeout 900` por spec, rc 124 vira falha nomeada, `timeout` ausente falha fechado; o `diario.yml` só roda por agenda e à mão, logo não é check exigido de PR.

Esta marca não afrouxa nada (frase do corpo confirmada pelo diff).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git e gh na cópia de revisão. Lacuna: `gitleaks` não está no PATH; as 28 linhas inseridas foram lidas à mão, sem forma de chave (busca por prefixos de token e cabeçalho de chave privada: 0). Sem suíte local: release sem código, a suíte inteira é a do CI acima.
