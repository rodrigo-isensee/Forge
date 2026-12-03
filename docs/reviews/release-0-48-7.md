---
tipo: review
contrato: 1
pedido: release-0.48.7
branch: melhoria/v048-marca-0487-resto
commit: f68be25ca38f3f292082a785571202927c6edbf3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: release-0.48.7, fragmentos do #1142 e do #1145 anexados ao [0.48.7] (E2.5)

1.ª rodada do PR #1146 (classe T, só documentação), no `Revisar-sha` f68be25c, numa cópia de revisão própria (`.forge/wt/v048-marca-0487-resto-tech-lead`, criada pelo `forge-copia clone --revisao`). O parecer anterior deste arquivo, da marca e da leva (E2.1, PR #1144, commit e12b14d3), fica no histórico do git (102011d3).

Diff revisado: `800ed5e4..f68be25c`, um commit, `chore(release): anexar à 0.48.7 os fragmentos do #1142 e do #1145 (release-0.48.7 E1.2)`. São 3 arquivos, com 2 inserções e 4 remoções.

## CI
- ci: f68be25ca38f3f292082a785571202927c6edbf3 verde

`gh run view 47096560440`: headSha f68be25c, `completed/success`. Em `gh pr checks 1146` passam a suíte 1/10 a 10/10 (python 3.12), a bateria (passos, verificações longas, python 3.14, pareceres), a instalação (python 3.14), o teto de pulados e a árvore já provada na develop. A `catraca` e a `catraca (conferência)` falham, e ficam fora desta conta (G3); a conferência acusa o corpo do PR sem `## Como medir` (R-CONTRIB), ver o Parecer. Não rerrodei a suíte. À mão rodei só `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`.

## O que conferi
- `CHANGELOG.md:38-39`: as duas linhas novas são cópia literal das linhas dos fragmentos `changelog.d/v048-grupo-d-escopo-entrega.md` (#1145, E14.1313) e `changelog.d/v048-hook-leitura-com-variavel.md` (#1142, E14.1371), os dois do tipo `### Corrigido`. Entraram no fim do `### Corrigido` do `## [0.48.7] - 2026-12-02`, antes do `## [0.48.6]`, e o `## [Não publicado]` segue vazio.
- Os dois fragmentos saíram, e `changelog.d/` ficou só com o `README.md`.
- A versão não subiu: `.claude-plugin/plugin.json` traz 0.48.7 na base 800ed5e4 e no head. O CHANGELOG e o manifesto batem.
- Mesmo formato do precedente #939 (anexo à 0.47.20: CHANGELOG com 2 inserções e 2 fragmentos removidos).
- Commit único, em Conventional Commits em português, com o pedido e a etapa na mensagem.

## Parecer
Aprovado. O [0.48.7] traz os fragmentos do #1142 e do #1145, os dois arquivos saíram de `changelog.d/` e a versão não subiu, que é o que a E1.2 pede, nem mais nem menos. O CI do Revisar-sha está verde. Fora do diff: a `catraca (conferência)` reprova o corpo do PR por faltar a seção `## Como medir` (R-CONTRIB). É texto do PR, que o autor corrige editando o corpo, sem commit; enquanto isso, o merge segue barrado.
