---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: f6de9eed56f5be3ee2c1714f79f75fd85b3c1757
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-merge-esperar-pareceres (E1.1917, PR 1446, revalidação)

Delta lido: `0deee7c3..f6de9eed`. Código: `bin/forge-fechar:2387-2388` (`nome_ref`) e `:2400` (o segundo braço do `case`). Testes: `tests/test_fechar_esperar_pareceres.py` (falso pelo frontmatter, S2 a S4, subTests `x`/`p1`, branch com barra). O resto do delta são os três pareceres e o mutante `-5.json`. `gh pr view 1446`: head `f6de9eed`, nada depois dele. A rodada anterior fica no git (`71269cc2`).

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 1 · informativa 2. Veredito: reprovado. O A1 anterior está corrigido, mas o nome tirado do `--ref` abre dois arquivos que não são parecer (A3, provado por S7 e S8).

## Gatilhos
Gatilhos: controle do fluxo de merge na develop, espera em segundo plano sem decisão de agente entre o último verde e o merge.

## Ataques
- **(1) S1 refeita: fechada.** Com os 3 pareceres em `docs/{reviews,qa,security}/x.md` (branch `melhoria/x`), o merge sai com rc 0, preso ao head final. Com `y.md`, para com rc 1 (`A 100644 docs/reviews/y.md`) e nenhum merge.
- **(2) Nome da branch: aberto.** Barra (`melhoria/aceites/p1`, S9) cai no `<pedido>.md` e para. Sem prefixo (`aceites`, S10) dá `aceites.md`, que não é subpasta, e para no `aceites/p1.md`. `..` e componente com ponto inicial o `check-ref-format` recusa (`bin/forge-fechar:309`, S12). Nenhuma pasta fora das quatro se abre. Já `melhoria/_modelo` e `melhoria/README` casam `docs/security/_modelo.md` e `docs/reviews/README.md`, que o `documentos` real ignora (`bin/forge-check:414`): o commit passa na espera e entra no merge (S7, S8, A3). `melhoria/p2` casa `p2.md` com `pedido: p2` (S11, A4).
- **(3) Falso pelo frontmatter: mais frouxo que o real, só no teste.** O falso não pula `README.md` nem `_*` e não confere `branch:`. Também acha `pedido:` fora do frontmatter. Por isso a suíte não pegaria S7 (A5). A guarda está no `case` do `forge-fechar`, que os testes de parada exercitam direto. Nenhum caminho de merge depende do falso.

## Achados
- A1 (bloqueante) bin/forge-fechar:2400 · estado: corrigido, S1 refeita: x.md junta e y.md para
- A2 (recomendado) tests/test_fechar_esperar_pareceres.py:88 · estado: corrigido, S2 a S4 viraram subTests de a1_ii e a1_v
- A3 (bloqueante) bin/forge-fechar:2387 · explorável: S7 · nome_ref sem a forma do pedido: branch melhoria/_modelo ou melhoria/README leva ao merge, sem review, mudança em docs/security/_modelo.md ou docs/reviews/README.md
- A4 (recomendado) bin/forge-fechar:2400 · não explorável: o nome é o da própria branch; casa parecer de outro pedido só se a branch reusa o nome de uma já mesclada, e o forge-check pr relê pelo frontmatter
- A5 (recomendado) tests/test_fechar_esperar_pareceres.py:36 · não explorável: só o teste; o falso não pula README.md nem _*, que o real pula, e não pegaria A3

## Sondas
- S1 · pareceres docs/{reviews,qa,security}/x.md na espera; forge-fechar p1 --ref melhoria/x --esperar-pareceres; depois só y.md · espera: x junta, y para · obtido: x rc 0 e um pr merge --match-head-commit <head final>; y rc 1 (A 100644 docs/reviews/y.md), zero merge
- S7 · branch melhoria/_modelo; acao_1 grava lixo em docs/security/_modelo.md, acao_2 a 4 os pareceres p1.md; forge-fechar p1 --ref melhoria/_modelo --esperar-pareceres · espera: para no _modelo.md · obtido: rc 0, 4 avanços, pr merge --match-head-commit 6d3984a com o _modelo.md
- S8 · o mesmo com branch melhoria/README e docs/reviews/README.md · espera: para · obtido: rc 0, merge com `A docs/reviews/README.md`

## Detalhe dos achados
- **A3.** Evidência: `bin/forge-fechar:2387` pega `nome_ref="${ref#*/}"` e só cai no pedido quando há barra. O `case` em `:2400` aceita então `docs/{reviews,qa,security,devops}/_modelo.md` e `README.md`, que não são parecer (o `documentos` pula `README.md` e `_*`, `bin/forge-check:414`). Caminho: o autor da branch, ou o agente que a cria, a nomeia `melhoria/_modelo` (ou `melhoria/README`). Na espera, ele envia um commit que reescreve o modelo de parecer (`docs/security/_modelo.md`, `docs/devops/_modelo.md`), que os agentes seguem como instrução. O commit entra na develop sem nenhum review do diff. Severidade: baixa. A ação exige um nome de branch fora do padrão de slug e o arquivo é texto, não código. Mesmo assim, bloqueia como defeito provado contra o requisito: só parecer avança. Correção mínima: usar `nome_ref` só se casar a forma do pedido (`^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$`, a mesma de `:259`) e não for `README`; senão, cair em `$pedido`. Teste: subTests `melhoria/_modelo` (com `docs/security/_modelo.md` e `docs/devops/_modelo.md`) e `melhoria/README` (com `docs/reviews/README.md` e `docs/qa/README.md`) param com `fora de parecer do pedido`. Esforço P. Dono: `tech-lead`.
- **A4.** S11: a branch `melhoria/p2`, no pedido p1, avança com `docs/qa/p2.md` de `pedido: p2`. O merge só sai com os pareceres do p1, e o arquivo é o do nome da branch. Fecha junto, se a correção do A3 também exigir, no blob do `alvo`, `pedido: $pedido` no frontmatter do arquivo A ou M. Opcional. Esforço P. Dono: `tech-lead`.
- **A5.** O falso deve pular `README.md` e `_*` como o `documentos` real (`bin/forge-check:414`). Sem isso, o teste do A3 passaria pelo falso. Esforço P. Dono: `qa-engineer`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head verde (run 49169860779, concluído com sucesso no `f6de9eed`); a catraca espera os pareceres.
- ci: f6de9eed56f5be3ee2c1714f79f75fd85b3c1757 verde

Ferramentas: leitura do delta, `tests/test_fechar_esperar_pareceres.py` local (20 testes, OK), 7 sondas (S1, S7 a S12) com o harness `EsperarPareceres` contra o head. Sem varredura de segredo nem de dependência: o delta não traz segredo, dependência nem workflow. `gitleaks`, `semgrep`, `zizmor` e `actionlint` não estão no PATH.
