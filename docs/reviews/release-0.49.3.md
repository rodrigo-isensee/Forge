---
tipo: review
contrato: 1
pedido: release-0.49.3
branch: melhoria/v049-marca-0493
commit: 29746b458cbd5d5c36d6cac3e1e47a62ad729725
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: release-0.49.3

Etapa E2.1: a marca da 0.49.3 (PR #1322, head e97f0986) e a leva inteira contra a `main` (`origin/main` 04129561, base de merge d46d5fb7, até o head; 21 commits na primeira linha: 20 merges e a marca), num parecer só. Sem suíte local (roda no CI, `R-REVIEW`) e sem mutação local (fica no CI); rodei só o teste da marca.

- ci: 29746b458cbd5d5c36d6cac3e1e47a62ad729725 verde

## Revalidação E2.6 (head 29746b45)
Delta lido: `forge-check parecer delta docs/reviews/release-0.49.3.md`, intervalo e97f0986..29746b45 sem o que veio da develop; no domínio só `CHANGELOG.md` (+2 linhas na `### Corrigido` da 0.49.3). O resto do delta veio do merge 217b5c7b da `develop` (#1321 e #1323, ambos `MERGED`, cada um com review, QA e segurança `parecer: aprovado` na árvore do head) e não se relê.

- CI: run 48084347096 no head 29746b45, `success`; `gh pr checks 1322` com todos os jobs do PR verdes (suíte 10/10, instalação, baterias, teto de pulados, árvore já provada, catraca e conferência); só `bateria (espera parecer)` pendente, à espera deste parecer.
- CHANGELOG: as linhas dos dois fragmentos apagados pelo 29746b45 (`changelog.d/v049-copia-nome-nao-utf8.md` e `changelog.d/v049-copia-varrer-fd.md`, lidos em `HEAD~1`) estão em `CHANGELOG.md:31` e `CHANGELOG.md:32` (`grep -xF`, 2 de 2); a seção 0.49.3 passa a 22 linhas `- `; `[Não publicado]` segue vazio.
- `changelog.d/` só com o `README.md`; `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` seguem em 0.49.3. `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `conferir --base origin/main`: "PR de release (versão mudou)", rc=0; `git diff --check` limpo; `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_changelog`: 102 testes, OK.
- Leva: 22 itens, os 20 da E2.1 mais o #1321 (E1.961, nome não UTF-8 no limpar e no varrer) e o #1323 (E1.976, varrer --apagar pelo fd, fecha o A1 recomendado da segurança da release); 66 pareceres de item aprovados.
- Regras afrouxadas: #1321 e #1323 sem o rótulo `afrouxa-regra` (`gh pr view`); a tabela abaixo segue com os mesmos 5 PRs.
- Tamanho: `forge-check pr release-0.49.3 --previo --base main` mede agora 688 linhas de código na leva (A1 atualizado).

## E2.1 (head e97f0986)
Run CI 48060290792 no head e97f0986: `success`, todos os jobs do PR verdes (suíte 10/10, instalação, baterias, teto de pulados, árvore já provada; os de push na develop pulados); Catraca 48060290867 e Obsoletas 48060290846 `success`. Os descendentes fa78d74c (parecer de devops) e 4db0cddd (parecer de segurança) só somam `docs/devops/` e `docs/security/`; o run do fa78d74c (48063103527) também saiu verde.

## Conferido na marca
- Manifestos: `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json:3` em 0.49.3; a `main` está em 0.49.2 (patch). O `marketplace.json` não tem campo de versão.
- CHANGELOG: `[Não publicado]` vazio (`CHANGELOG.md:5`), seção `[0.49.3] - 2026-12-08` (`CHANGELOG.md:7`) com 20 linhas `- ` (Adicionado, Alterado, Corrigido), acima de `[0.49.2]` (`CHANGELOG.md:32`). A linha de cada um dos 20 fragmentos apagados pelo commit da marca (lidos em `HEAD~1`) está na seção (`grep -qF`, 20 ok, falta 0).
- `changelog.d/` só com o `README.md`; o commit da marca são os 2 manifestos, o `CHANGELOG.md` e os 20 fragmentos apagados (23 arquivos), sem arquivo protegido.
- Ferramentas no head: `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0; `bin/forge-changelog conferir --base origin/main`: "PR de release (versão mudou)", rc=0; `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.2 | versão da release: 0.49.3", rc=0; `git diff --check origin/main HEAD`: limpo.
- Teste da marca: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_changelog`: 102 testes, OK. O resto vale pelo CI do head.
- Commit da marca e97f0986 (E1.1): Conventional Commits em português (`R-FLUXO`, `R-VERIFY`).

## Conferido na leva (origin/main..head)
- 20 PRs, todos `MERGED` na `develop` (#1278, #1294, #1298 a #1303, #1307 a #1318); a primeira linha são os 20 merges e o commit da marca, sem commit direto fora de PR. A `main` não tem conteúdo fora da base de merge (`git diff HEAD...origin/main` vazio; só os merges de promoção).
- Pareceres dos itens na árvore do head: 60 arquivos em `docs/reviews/`, `docs/qa/` e `docs/security/` (3 por item, 20 itens), todos `parecer: aprovado` no frontmatter. Não refiz os reviews dos itens; vale o portão de cada um.
- A tabela de PRs do corpo do #1322 bate com os merges da leva e com as 20 linhas da seção 0.49.3.
- Tamanho: `forge-check pr release-0.49.3 --previo --base main` mede 654 linhas de código na leva (A1).

## Regras afrouxadas
Os 5 PRs com o rótulo `afrouxa-regra` (`gh pr view`), o controle que a catraca cobrou e o motivo dado no PR; a mesma tabela está no corpo do #1322:

| PR | Item | Controle tocado | Regra | Motivo no PR |
|---|---|---|---|---|
| #1278 | E1.689, link físico a HEAD e às refs recusado | `hooks/conformidade.py` (trecho do dono, decisão de 07/12 16:33), `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real (catraca); aperta: o link físico pelo `git rev-parse` passa a ser recusado. |
| #1302 | E1.879, etapa só sai entregue pela linha que a entrega | `bin/forge-check` (`proximo`) | R-CONFORMIDADE | Sem afrouxamento real (catraca); aperta: "não entregue" e "a ser entregue" deixam de fechar a etapa. |
| #1301 | E1.846, recusa abrir PR com conflito | `bin/forge-abrir-pr` | R-CONFORMIDADE | A linha `Rótulo:` do PR ficou com o texto do modelo (A2); a mudança aperta: recusa nova, e mutante e catraca seguem recusando antes. |
| #1298 | E1.848, recusa por folga fora de falhas | `scripts/placar-mutacao.py`, `bin/forge-testes` | R-CONFORMIDADE | Sem afrouxamento real (catraca); o placar é medida, não portão. |
| #1308 | E1.901, promoção normaliza a base | `bin/forge-check` (`promocao`) | R-CONFORMIDADE | Sem afrouxamento real (catraca): mais nomes de base (`origin/`, `refs/heads/`, `refs/remotes/origin/`) contam como `homolog` e `main`, mas a promoção segue exigindo o head na ponta da integração anterior (li o diff); parecer de segurança no PR. |

Dos 5, nenhum afrouxa de fato: três apertam (#1278, #1302, #1301), o #1298 só muda a medida do placar e o #1308 alinha `promocao` a `tres_da_catraca` sem tirar a exigência do head. O rótulo vem só do arquivo de controle tocado.

## Achados
- A1 (recomendado) CHANGELOG.md:7 · `forge-check pr release-0.49.3 --previo --base main` mede 688 linhas de código na leva (654 na E2.1), acima do teto do H1; o corpo do #1322 não traz a linha. O PR homolog -> main (E3.1) deve trazer `teto: excedido, 688 linhas, <motivo>`.
- A2 (recomendado) CHANGELOG.md:16 · O corpo do #1301 (já mesclado) deixou a linha `Rótulo:` com o texto do modelo; o motivo veio só da tabela do #1322. Cartão: o `forge-check pr` recusar a linha `Rótulo:` igual ao modelo quando o PR tem o rótulo `afrouxa-regra`.
- A3 (recomendado) CHANGELOG.md:31 · O corpo do #1322 não cita o #1321 nem o #1323 (a tabela de PRs tem 20 de 22 itens); na E3.1, o corpo do #1322 e o do PR homolog -> main listam os 22.

## Sondas

## Parecer
Aprovado no head 29746b45 (revalidação E2.6): o delta no domínio são as 2 linhas do CHANGELOG, iguais aos fragmentos apagados, a leva tem 22 itens e o CI do head está verde; A3 entra no texto dos PRs da E3.1. Na E2.1, aprovado no head e97f0986. A marca junta os 20 fragmentos sem perda nem acréscimo, os dois manifestos batem com a seção do CHANGELOG, e a leva contra a `main` tem só PRs integrados, com os pareceres dos itens aprovados e o CI do head verde. A tabela acima traz o motivo de cada um dos 5 PRs com `afrouxa-regra`, nenhum com afrouxamento real. A1 e A2 são recomendados: A1 entra no texto do PR da E3.1; A2 vira cartão depois do merge.
