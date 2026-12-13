---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-0497
commit: 66caf3246281726ef31ab322f12900276d08a2d1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (E1.1705), marca da 0.49.7 (PR 1425)

Revisado na cópia de revisão `forge-copia clone --revisao`, head 66caf324 sobre a base 3b5cb8d9 (merge do #1418). Depois de 66caf324 o PR só ganhou os commits de parecer 255ac629 (QA) e 795a0cbb (review), que tocam só `docs/qa/` e `docs/reviews/`.

- ci: 66caf3246281726ef31ab322f12900276d08a2d1 verde

`gh run list --commit 66caf324`: CI (run 49053000831), Catraca e Obsoletas concluídos em success; no CI, suíte 10/10, instalação, bateria (passos, pareceres, verificações longas, python 3.14), teto de pulados e árvore já provada verdes. O run 49056156322 do head 795a0cbb (só pareceres depois) também verde; só `bateria (espera parecer)` pendente, que espera este parecer.

## Gatilhos
Gatilhos: nenhum (release: só a marca; nenhum arquivo de controle tocado nesta branch).

## O que foi conferido
- Só a marca: `git diff --stat 3b5cb8d9 66caf324` dá 23 arquivos: `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e 20 apagados em `changelog.d/`, que fica só com o `README.md`. Um commit só na branch até o head revisado.
- Versões: as duas `"version"` passam de 0.49.6 a 0.49.7 e batem entre si (`.claude-plugin/plugin.json:3`, `dev/.claude-plugin/plugin.json:3`).
- CHANGELOG: as 20 linhas da seção `[0.49.7] - 2026-12-12` são, texto a texto e com o cabeçalho de seção do fragmento, as 20 linhas dos fragmentos apagados (diff ordenado de `seção|linha` vazio): 9 Adicionado, 5 Alterado, 6 Corrigido.
- Período: `git log --first-parent da7ae52b..3b5cb8d9` (da marca da 0.49.6 ao corte) dá 23 merges: os 20 da tabela do corpo e #1404, #1405 e #1409, que já estão na `main` e na `homolog` (`git merge-base --is-ancestor` contra as duas), publicados na 0.49.6.
- Regras afrouxadas (lista para o PR da `main`): no período, têm o rótulo `afrouxa-regra` #1397, #1401, #1412, #1405 e #1409; os dois últimos já chegaram à `main` na 0.49.6. A lista do corpo (#1397, #1401, #1412, com o arquivo de controle e o declarado; #1412 afrouxa a ADR 0019 seção 3 e CA3 pela D-3 do dono) está completa para a 0.49.7, pois a `main` está na 0.49.6 com #1405 e #1409 dentro.
- Segredos: o diff é só texto de changelog e versão; nenhuma forma de chave nas linhas inseridas (busca por prefixos de token e de chave privada vazia).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git e gh na cópia de revisão. Lacuna: `gitleaks` não está no PATH (leitura manual do diff, 27 linhas inseridas). Sem suíte local: release sem código, a suíte inteira é a do CI acima.
