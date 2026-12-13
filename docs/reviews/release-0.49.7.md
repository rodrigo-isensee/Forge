---
tipo: review
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 9b6240bee3c8fde651a97ab312e9874dd2ce6391
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: release-0.49.7

Etapa E2.1: a leva da 0.49.7 inteira contra a `main` (`origin/main` 0e5f4664, base de merge a7659777) até a junção 9b6240be da marca (PR #1425) na `develop`, o `Revisar-sha`. Leva: `git diff --stat origin/main...9b6240be`, 162 arquivos, +6992 −98. Sem suíte nem mutação locais (a suíte roda no CI, `R-REVIEW`).

- ci: 9b6240bee3c8fde651a97ab312e9874dd2ce6391 verde

## CI
Sem PR ainda (é da E3.1): vale o CI da `develop` no 9b6240be. Run 49058583727 (CI, push na `develop`), `completed success`: as 10 partes da suíte (push na `develop`) e `árvore do PR já provada` em `success`, os jobs de PR em `skipped`. O passo `release exige versão nova e changelog fechado` só roda no PR para `homolog` ou `main`, logo esse CI não o exercitou (ver A1).

## Conferido na leva
- Primeiro pai `origin/main..9b6240be`: 21 merges de item e a marca, sem commit direto: #1394, #1396, #1397, #1398, #1399, #1400, #1401, #1402, #1403, #1406, #1407, #1408, #1412, #1413, #1414, #1415, #1416, #1418, #1419, #1420, #1424 e a marca #1425. O brief fala em 20 itens; são 21, e o 21.º (#1424) é o do A1.
- Pareceres dos itens: cada um dos 22 PRs tem `docs/reviews`, `docs/qa` e `docs/security` com `parecer: aprovado` no 9b6240be (pelo `headRefName` de cada PR). Não refiz os reviews dos itens; vale o portão de cada um.
- Marca 66caf324 (#1425): `CHANGELOG.md` com 20 linhas na `[0.49.7]`, `[Não publicado]` vazio, manifestos em 0.49.7 (`.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`), `main` em 0.49.6. O pai da marca é 3b5cb8d9 (#1418, antes do #1420); `git merge-base --is-ancestor 846e0eb7 66caf324` falha: a marca foi feita sem o #1424 (merge 846e0eb7, 23:43:55; a marca, 22:30:20) e mesclada depois dele.
- Ferramentas no 9b6240be:
  - `bin/forge-changelog conferir-release`: "Há fragmentos em changelog.d/ (v049-ritmo-aviso-limite.md): rode `bin/forge-changelog release <versão> <data>` para juntá-los e apagá-los.", rc=1;
  - `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.6 | versão da release: 0.49.7", com o mesmo aviso de fragmento, rc=1;
  - `bin/forge-changelog conferir --base origin/main`: "versão base: 0.49.6 | versão do PR: 0.49.7", rc=1 só pelo CHANGELOG-BRANCH do mesmo fragmento;
  - `git diff --check origin/main 9b6240be`: uma linha, `docs/avaliacoes/auditoria-testes-2611.md:22: trailing whitespace` (A2).

## Regras afrouxadas
Os PRs da leva com o rótulo `afrouxa-regra` e o `forge-check afrouxamentos --prs 1397,1401,1412` (ref 9b6240b): "rotulados=3 real=0 so-protegido=3 sem-violacao=0 sem-commit=0 erro-git=0".

| PR | Item | Controle tocado | Ferramenta | Declarado e decisão |
|---|---|---|---|---|
| #1397 | v049 E1.1495, o selo do brief confere o `Cobre:` contra etapas, Entregar e papel | `bin/forge-check` (`conferir_cobre`) | so-protegido | **Aperta, sem afrouxamento real**: o selo passa a recusar `Cobre:` fora das etapas, ausente do Entregar ou de outro papel; o rótulo é o que a catraca pede por tocar `bin/forge-check`; critério de reversão no PR (brief legítimo reprovado pela linha `Cobre:`). |
| #1401 | v049 E1.1545, `partes_com_arquivo_em_comum` (H10 PR-2) | `bin/forge_tamanho.py` | so-protegido | **Sem afrouxamento real**: função nova, sem chamador; o rótulo vem do arquivo protegido; plano da 0.49.7 (DECISÃO DO DONO 2026-12-10 18:45, v049); critério de reversão no PR. |
| #1412 | v049 E1.1593, o `publicar` aceita o `commit:` ancestral do head com só pareceres depois | `bin/forge-check`, `bin/forge_pareceres.py`, `docs/adr/0019-parecer-como-status.md` | so-protegido | **Afrouxa o texto de controle** da ADR 0019 (seção 3 e CA3), declarado no título; a leitura segue exigindo o head; liberado pela D-3 (DECISÃO DO DONO 2026-12-10 08:25, v049); medida (0 recusas nas próximas 5 entregas C) e critério de reversão (um status com commit fora das pastas de parecer no intervalo) no PR. |

A ferramenta não acha afrouxamento real em código em nenhum dos três; afrouxa de fato só o #1412, no texto da ADR 0019, com a decisão do dono no pedido v049. A marca não toca arquivo protegido.

## Achados
- A1 (bloqueante) changelog.d/v049-ritmo-aviso-limite.md:1 · a marca 66caf324 nasceu sem o #1424 e foi mesclada depois dele: o fragmento ficou fora da [0.49.7] e o conferir-release.py dá rc=1 no 9b6240be, o que reprova o passo de release do PR homolog→main. Corrigir: nova marca que junte o fragmento na [0.49.7].
- A2 (recomendado) docs/avaliacoes/auditoria-testes-2611.md:22 · espaço no fim da linha (`git diff --check origin/main 9b6240be`), vindo do cce57608; tirar junto com a correção da marca.

## Parecer
Reprovado no 9b6240be. Os 21 itens trazem os três pareceres aprovados e o CI da `develop` está verde, e a tabela das regras afrouxadas (#1397, #1401, #1412) fecha com a ferramenta: só o #1412 afrouxa, no texto da ADR 0019, com a D-3 do dono. Mas a release não está fechada: o #1424 entrou na `develop` entre o corte da marca e a junção dela, e o fragmento dele segue em `changelog.d/`. O `conferir-release` falha no `Revisar-sha`, e o PR homolog→main cairia nesse passo. Volta ao autor da marca: uma correção na `develop` que leve o fragmento para a `[0.49.7]` (a release passa a 21 itens) e, depois, um novo `Revisar-sha` para os quatro portões.
