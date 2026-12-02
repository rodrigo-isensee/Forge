---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-claude-md-versao-ate-9
commit: 37ddb1fabb68688da4292ded8e5db833ef5e43e7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 E14.1377 (revalidação, só o delta: patch aprovado aplicado pelo dono no `.claude/CLAUDE.md`)

A 1ª rodada (E14.1329, aprovada no head `5ba421ce`) fica no git. Delta lido: `forge-check parecer delta` dá `5ba421ce..37ddb1fa`; no domínio só `.claude/CLAUDE.md` (a linha `- **Versão:**`); fora dele `changelog.d/v048-claude-md-versao-ate-9.md` e `tests/test_changelog.py`, ambos parte do patch aprovado.

- ci: 37ddb1fabb68688da4292ded8e5db833ef5e43e7 verde via 791cceb5370de1e98cdb085b874af3ba019e1410

Delta E14.1393: PR 1137 em rascunho com o rótulo `afrouxa-regra`; `gh pr checks 1137` rc=0 no head `791cceb5`, todos `pass` (suíte 10/10, instalação, bateria, catraca; em `skipping` só os jobs de push na develop e a cobertura informativa). `37ddb1fa..791cceb5` toca só os 3 pareceres; `forge-check parecer delta`: nenhum arquivo do domínio mudou. O CI rodou no descendente 791cceb5 (diff desde o commit: só em pareceres), daí a forma via (PARECER-LE-O-CI, G3.7). Veredito inalterado.

Gatilhos: texto de regra em arquivo travado (`.claude/CLAUDE.md`), aplicado pelo dono.

## Conferência do delta
- Commit do dono igual ao patch aprovado: o patch `docs/propostas/v048-claude-md-versao-ate-9.patch` (blob `b1115f00`, o mesmo no head do parecer anterior e no head novo) aplicado com `git apply --cached` num índice temporário sobre `21e5cbbb` (pai do commit do dono) dá a árvore `59bc1a5f`, idêntica à árvore de `37ddb1fa`; `git diff --stat` entre as duas é vazio. Nada além do patch mudou.
- O commit `37ddb1fa` toca só os 3 arquivos do patch (`.claude/CLAUDE.md` 1 linha trocada, fragmento novo, +9 no teste); nenhum hook, workflow, `bin/` nem `tests/config.json`.
- Teste novo `test_regra_de_versao_do_claude_md_diz_o_corte_no_9` passa no head (1 teste, OK).
- O que a 1ª rodada conferiu (não afrouxa, texto bate com `bin/forge-contador` e `bin/forge-changelog`, sem caractere invisível) vale pelos mesmos bytes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, `git apply --cached` em índice temporário, comparação de árvores, teste afetado, `gh pr checks`. Ausentes no ambiente (lacuna, não instaladas): gitleaks, semgrep, osv-scanner, zizmor; o delta não toca workflow, dependência nem segredo.
