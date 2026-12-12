---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-0496
commit: 197317d1802e725bc3c20e3dc21ee8e32d803c65
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (E1.1511), marca da 0.49.6 (PR 1395)

Revisado na cópia de revisão `forge-copia clone --revisao`, head 197317d1 sobre a base 34899e71 (merge do #1393).

- ci: 197317d1802e725bc3c20e3dc21ee8e32d803c65 verde

`gh pr checks 1395` no head: todos os checks concluídos verdes (suíte 10/10, instalação, catraca, pareceres, passos, verificações longas, teto de pulados, árvore já provada); só `bateria (espera parecer)` pendente, que espera este parecer.

## Gatilhos
Gatilhos: nenhum (release: só a marca; nenhum arquivo de controle tocado nesta branch).

## O que foi conferido
- Só a marca: `git diff --name-status origin/develop HEAD` dá 23 arquivos, 3 modificados (`.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md`) e 20 apagados, todos em `changelog.d/`; `changelog.d/` fica só com o `README.md`. Um commit só na branch (197317d1).
- Versões: as duas `"version"` passam de 0.49.5 a 0.49.6 e batem entre si (`.claude-plugin/plugin.json:3`, `dev/.claude-plugin/plugin.json:3`).
- CHANGELOG: as 20 linhas novas da seção `[0.49.6] - 2026-12-10` são, texto a texto, as 20 linhas dos fragmentos apagados (diff ordenado vazio, nenhuma perdida nem alterada), e cada uma está na seção do cabeçalho do seu fragmento (2 Adicionado, 6 Alterado, 12 Corrigido).
- Período: `git log --first-parent ac420853..34899e71` dá os 22 merges listados no corpo (#1366 a #1393, sem #1368 a #1372 e #1377, que são de antes ou de outras bases).
- Regras afrouxadas: `gh pr list --state merged --base develop --label afrouxa-regra` e `gh pr view` de #1366 a #1393 dão, no período, exatamente #1366, #1367, #1378, #1382 e #1390, os cinco listados no corpo com o arquivo de controle e o declarado; #1372 (homolog) e #1377 (main) têm o rótulo mas não são da develop.
- Segredos: o diff é só texto de changelog e versão; nenhum valor de credencial nas linhas novas.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git e gh na cópia de revisão. Lacuna: `gitleaks` não está no PATH (leitura manual do diff, 27 linhas inseridas). Sem suíte nem mutação, por ordem do brief; a suíte inteira é a do CI acima.
