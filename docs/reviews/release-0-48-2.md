---
tipo: review
contrato: 1
pedido: release-0.48.2
branch: melhoria/marca-0.48.2
commit: c0bd2930967cfa5420ce940934e0f3b6d32ffc70
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: release-0.48.2

E2.2, 1ª rodada no head c0bd2930 do PR #1023: a marca da 0.48.2 na `develop` e a leva de 21 PRs contra a `main` (0.48.1). Os 21 PRs já passaram pelos três portões um a um; aqui confiro a marca e a lista de regras afrouxadas que vai no PR `homolog` → `main` (E3.1).

## CI
- ci: c0bd2930967cfa5420ce940934e0f3b6d32ffc70 verde

Run 46285815015 (headSha c0bd2930, `completed success`): suíte 1/5 a 5/5, bateria, instalação e teto de pulados verdes. Os jobs `push na develop` foram pulados, como devem ser. Depois disso, o head do PR foi para b14b718e, que só acrescenta `docs/security/release-0-48-2.md`.

## Marca (diff 3f8d2794..c0bd2930, 24 arquivos)
- Versão: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.1 para 0.48.2, a `main` está em 0.48.1 e o `marketplace.json` não tem campo de versão. A subida de patch segue a série das releases (0.48.1, 0.47.16), feita pela diretriz 34.
- CHANGELOG: a seção `## [0.48.2] - 2026-11-29` fica abaixo de `[Não publicado]`, com 4 itens em Adicionado, 5 em Alterado e 13 em Corrigido, 22 entradas ao todo. Os 21 fragmentos apagados (`changelog.d/v048-*.md`, o `v048-selo-ej34-sonda.md` com 2 entradas) têm cada um a primeira linha presente no CHANGELOG: 21 de 21, nenhum faltando. Em `changelog.d/` sobrou só o `README.md`.
- Leva: `git log --first-parent origin/main..c0bd2930` traz 22 commits, os merges #997, #998, #1001, #999, #995, #996, #1000, #1007, #1002, #1004, #1005, #1008, #1010, #1009, #1012, #1014, #1013, #988, #1017, #1016 e #1018, mais a marca. São os mesmos 21 PRs do brief, todos `MERGED`, e nenhum item fora da lista.
- `scripts/pesos-do-ci.py --repo <dono/repo> --conferir` deu rc=0 sem saída, ou seja, os pesos não estão velhos. O `tests/pesos-d4.json` não foi regerado nesta marca (o último commit dele é o #913, de 27/11). Registro isso como medida, sem achado, porque o `--conferir` passou.

## Regras afrouxadas da leva (lista para o PR da main)
Rodei a catraca local da cabeça contra a `main` (`python3 -I tests/catraca.py --base origin/main --head HEAD`). Ela deu rc=1 por estes motivos, todos de PR que já está na lista:
- invariante removido de `docs/regras/R-LIMITES.md` ("O rótulo `afrouxa-regra` é só do dono do Forge"): #1000;
- 2 testes de `tests/test_testes_tocados.py` apagados ou renomeados: #1012;
- mudança em `bin/forge-check`: #996, #1007, #1013 e #1017;
- mudança em `hooks/conformidade.py`: #995;
- mudança em `hooks/parecer.py`: #1009.

Os avisos "valor esperado trocado", que não barram, vêm de `tests/test_fechar*.py` (#1014, troca de squash para merge commit, coberta pela mudança de R-FLUXO e da ADR 0012 do #1009 e pela decisão do dono de 29/11 09:05), de `tests/test_maquina.py` (#1005) e de `tests/test_testes_tocados.py` (#1012).

A lista certa e completa para o PR da `main` tem 11 PRs:
- com o rótulo `afrouxa-regra`, aplicado pelo login do dono: #995, #996, #1000, #1007, #1009, #1012, #1013, #988 e #1017;
- com `[afrouxa-regra: ...]` no título, sem rótulo: #1005 (R-TETO, vagas fixas trocadas por carga e memória, ordem do dono de 28/11 21:44) e #1010 (decisão do dono 28/11 11:47 C). A catraca não pediu rótulo para eles, e o `--modo rotulados` não os lista. Por isso entram à mão no corpo do PR da `main`.

Nenhum outro PR da leva declara afrouxamento no título, nos commits ou no fragmento: procurei "afrouxa" em `1f9ed13c0..3f8d2794`. Os arquivos de controle tocados que a catraca não acusou (`hooks/decisao.py`, `hooks/vigia.py`, `hooks/pesado.py`) vêm de #1001, #1005 e #1018. Pela R-LIMITES (#1000), o rótulo na `main` continua só do dono: a catraca do PR da `main` vai esperar o rótulo dele sobre essa lista.

## Parecer
Aprovado. A marca bate: as duas versões estão em 0.48.2, o CHANGELOG tem os 21 fragmentos e os fragmentos foram apagados. A lista de 11 regras afrouxadas está certa e completa: os 9 com rótulo e os 2 que só declaram no título cobrem tudo o que a catraca acusa contra a `main`. Fiz review contra o CI do head e não rerrodei a suíte, que não é minha (G3).
