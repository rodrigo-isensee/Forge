---
tipo: review
contrato: 1
pedido: release-0.49.0
branch: melhoria/v049-release-0490
commit: 7d0f2660dd60460e2dee6267190198d778d026bd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: release-0.49.0, marca da 0.49.0 e leva inteira contra a main (PR 1225, E1.505)

Revisor em clone próprio (`forge-copia clone ... --revisao`), head 7d0f2660 igual ao `Revisar-sha:`. Primeira rodada.

- ci: 7d0f2660dd60460e2dee6267190198d778d026bd verde

## Conferências
- CI: run 47530288304 (CI) com `headSha` 7d0f2660, `completed success`: suíte 10/10, instalação (python 3.14), verificações longas, passos, pareceres, teto de pulados, árvore já provada na develop; Catraca 47530288384 `success`. Os `skipping` são os jobs de push na develop; o único pendente é `bateria (espera parecer)`, que depende deste parecer.
- Junção: a árvore da `origin/main` (ca9fcca2) é idêntica à do merge da marca 0.48.9 na develop (ba53eebf, o `Base-sha:`; `git diff --stat` vazio); `HEAD..origin/main` só traz os merges de promoção e de homolog → main, sem conteúdo. `git log --first-parent ba53eebf..HEAD^` dá 20 PRs (#1201 a #1223, ver tabela), e `HEAD^` = `origin/develop` (a0bd9980), o corte declarado no commit. Diff da leva contra a main: 135 arquivos, +5062 −127.
- Fragmentos: o commit da marca apaga 20 fragmentos, um por branch da leva (lista dos apagados igual à lista das branches mescladas); cada linha `- ` deles, lida em `HEAD^`, aparece literal no `CHANGELOG.md`; a seção [0.49.0] tem 21 entradas (o fragmento `v049-entrega-escopo-lote` trazia duas), igual ao número de linhas `- ` acrescidas. `changelog.d/` fica só com o `README.md`; `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`.
- Versão: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` sobem de 0.48.9 para 0.49.0, igual ao `## [0.49.0] - 2026-12-05` do `CHANGELOG.md`; `[Não publicado]` vazio. `scripts/conferir-release.py --base origin/main`: `versão base: 0.48.9 | versão da release: 0.49.0`, rc 0. Minor: a leva é compatível (Alterado e Corrigido, nenhuma quebra para os projetos). Sem tag `v0.49.0` local nem no remoto.
- Idioma: seção [0.49.0] em português, subseções `### Alterado` e `### Corrigido`.
- Escopo do commit da marca: só os dois manifestos, o `CHANGELOG.md` e os 20 fragmentos; sem código nem guarda, sem mutante a declarar.
- Rótulos: lidos pelo `gh pr view <n> --json labels` nos 20 PRs; 9 têm `afrouxa-regra`, os outros 11 não têm rótulo.

## Regras afrouxadas (para a Lista da main no PR homolog → main)
| PR | Item | Rótulo | Motivo (corpo do PR e parecer de segurança) |
|---|---|---|---|
| #1198 | E1.299 catraca: espera do rótulo cedo e a volta medida com a base mesclada | afrouxa-regra | `tests/catraca.py` protegido; a volta deixa de atribuir à branch a troca de valor esperado que a base fez no mesmo teste (com conflito, a medida antiga); segurança: gatilho R-CONFORMIDADE, teste afrouxado na volta |
| #1202 | E1.308 G2 R2: origin só https e ssh | afrouxa-regra | `bin/forge_pareceres.py` protegido; aperta (recusa `http://`); segurança: afrouxa não |
| #1204 | E1.298, E1.328 entrega: spec herdada e anexo do brief do portão | afrouxa-regra | `bin/forge-check` protegido; o `entrega` deixa de cobrar a mutação da spec trazida pela develop e aceita como anexo o arquivo do portão declarado no brief; segurança: afrouxa não |
| #1205 | E1.336 G2 R3: POST pela tupla conferida | afrouxa-regra | `bin/forge-check` e `bin/forge_pareceres.py` protegidos; aperta (destino fixo); segurança: afrouxa não |
| #1211 | E1.385 catraca: conferência da mesma tentativa | afrouxa-regra | `.github/workflows/catraca.yml` protegido; aperta (nova guarda no agregador); segurança: afrouxa não |
| #1213 | E1.401 promover: conferir-ref lista todas as causas | afrouxa-regra | mutantes de outros pedidos realinhados (`v048-erros-p4.json` M3, `z075-promover-conferir-ref.json` M4) ao novo formato da lista de passos; segurança: afrouxa não |
| #1214 | E1.416 catraca: vermelho da rodada substituída | afrouxa-regra | `.github/workflows/catraca.yml` protegido; só texto de diagnóstico; segurança: afrouxa não |
| #1216 | E1.418 G2 R4: origin pelo git_lido | afrouxa-regra | `bin/forge_pareceres.py` protegido; aperta (sem `GIT_*` herdado); segurança: afrouxa não |
| #1221 | E1.456 abrir-pr: escopo com raiz, HEAD e merge-base | afrouxa-regra | segurança: afrouxa sim, só no `forge-abrir-pr` e só até o que o `forge-check entrega` já aceita (spec de outro pedido realinhada, caso de hook lido pelo teste declarado); nenhuma regra com ID, invariante nem teste relaxado |

Sem rótulo: #1201, #1203, #1206, #1207, #1208, #1210, #1212, #1215, #1217, #1222, #1223.

## Parecer
Aprovado. A marca junta os 20 fragmentos da leva na seção [0.49.0], em português, sem perda nem sobra; os dois manifestos e o `CHANGELOG.md` batem em 0.49.0; `changelog.d/` fica vazio; a leva contra a main é exatamente os 20 PRs desde a 0.48.9, e o CI do head 7d0f2660 está verde. A tabela acima traz os 9 PRs com `afrouxa-regra` e o motivo de cada um para a Lista da main.
