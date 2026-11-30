---
tipo: review
contrato: 1
pedido: release-0.48.3
branch: melhoria/release-0-48-3-pareceres
commit: d2e949a4be52ff1719cafc328c68c3531e11f03a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: release-0.48.3

E2.1, 1ª rodada: a leva da 0.48.3 contra a `main` (`origin/main..d2e949a4`, a `main` em 24d716b5, 0.48.2). Os PRs da leva já passaram pelos três portões um a um. Aqui confiro a marca, a leva, a catraca contra a `main` e a lista de regras afrouxadas que vai no PR `homolog` → `main` (E3.1). Fiz o review numa cópia própria, com `refs/pull/*/head` buscados.

## CI
Esta branch não tem PR, então não afirmo CI verde do parecer. Registro só o CI do código revisado: o push na `develop` do d2e949a4 (run 46402015639, `success`) saiu pelo job "árvore do PR já provada". A árvore d0fe50e6 é a mesma do head fb32b845 do PR #1046, e lá o CI (run 46398162477), a Catraca (46398162559), a Espera e as Obsoletas ficaram `success`. Não rerrodei a suíte.

## Marca (#1046, fb32b845)
- Versão: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.2 (a `main`) para 0.48.3. A subida é de patch, como na série das releases (diretriz 34).
- CHANGELOG: a seção `## [0.48.3] - 2026-11-30` tem 2 entradas em Adicionado, 5 em Alterado e 16 em Corrigido, 23 ao todo. Foram apagados 23 fragmentos `changelog.d/v048-*.md`, e a primeira linha de cada um está no CHANGELOG (23 de 23). Em `changelog.d/` sobrou só o `README.md`.
- Leva: `git log --first-parent origin/main..d2e949a4` traz 24 merges, os 23 itens (#1022, #1019, #1011, #1021, #1003, #1025, #1020, #1030, #1034, #1027, #1033, #1024, #1031, #1037, #1015, #1038, #1032, #1036, #1039, #1040, #1042, #1045, #1041) e a marca (#1046). Todos estão `MERGED`, e nenhum item fica fora da lista.

## Catraca contra a main
O CI do PR roda a catraca e o `bin/forge-mutante` da base, que é a `main` no PR da `main` e a `homolog` na promoção. A árvore da `homolog` (cd02d1db) é igual à da `main`. Rodei os dois arquivos da `main` sobre a cabeça d2e949a4, `--base origin/main`, e a catraca caiu com traceback (sonda S1). O `regra_guardas_dos_hooks` chama `por_que_nao_cobre`, que faz `m["de"].encode`. Esse código não aceita o mutante de várias trocas (#846, já na `main`). A leva traz o primeiro mutante assim numa spec: o M5 de `tests/mutantes/v0480-fechar-limpar-clone.json`, do #1045 (e9456a5a). No #1045, a catraca passou porque o diff não tinha Python de controle, e a regra sai cedo. Contra a `main`, o diff tem `hooks/conformidade.py`, `hooks/pesado.py` e `tests/catraca.py`. O check `catraca` dos PRs `develop` → `homolog` e `homolog` → `main` fica vermelho, e o E3.1 trava.

Para ver o resto, rodei de novo com uma cópia local do `forge-mutante` que pula o `de` em lista (só na pasta de rascunho, sem commit). Saiu rc=1, e cada motivo vem de PR rotulado:
- valores esperados trocados e 1 teste apagado (`test_pesado_fila.py::Fila.test_aguardando_o_dono_so_na_secao`) em `test_maquina`, `test_pesado_fila`, `test_pesado_v046`, `test_sandbox_controle`, `test_agentes_clone` e `test_hooks_volta_propriedades`, mais a guarda apagada em `hooks/pesado.py:88` sem mutante: #1040;
- `hooks/conformidade.py`: #1011 e #1036;
- `tests/catraca.py`: #1031 (e #1019, que só aperta);
- `bin/forge-check`: #1032;
- `.github/workflows/ci.yml`: #1015;
- `.github/workflows/espera.yml`: #1041.

## Regras afrouxadas da leva (lista para o PR da main)
Os 9 PRs com o rótulo `afrouxa-regra` foram todos rotulados pelo login do dono (eventos `labeled` entre 29/11 18:02 e 30/11 09:17 UTC):
- #1011: HOOK-PROPRIA-COPIA (declara que aperta o controle);
- #1020: R-SEGURANCA, decisão do dono de 28/11 11:47 C;
- #1031: R-REVIEW, a espera de revisão fica amarela, ordem do dono de 29/11;
- #1015: `ci.yml`, reaproveita a suíte da mesma árvore, ordem do dono de 29/11;
- #1032: o escopo da entrega reconhece spec -N, fragmento da marca e caso declarado (defeito);
- #1036: R-CONFORMIDADE, a leitura com variável libera e a escrita segue recusada, ordem do dono de 27/11;
- #1040: R-TETO, parte pesado, decisão do dono de 29/11 opção 1b;
- #1039 e #1041: rótulo exigido pela catraca por tocarem arquivo de controle, sem `[afrouxa-regra:` no título. O corpo dos dois diz "sem afrouxamento real (catraca)". O #1041 só acrescenta o job `espera-amarela` com `statuses: write`. O #1039 é uma proposta, a ser aplicada pelo dono, para o pre-push do modelo.

Nenhum PR declara afrouxamento só no título sem rótulo. Procurei "afrouxa" nos commits da faixa e no CHANGELOG: o #1022 e o #1037 citam o nome do rótulo porque tratam dele, sem afrouxar nada. A entrada do #1040 no CHANGELOG declara "afrouxa R-TETO". O rótulo na `main` segue só do dono (R-LIMITES).

## Achados
- A1 (bloqueante) tests/mutantes/v0480-fechar-limpar-clone.json:49 · o M5 com `de`/`para` em lista derruba a catraca da base (main e homolog) contra a leva, com AttributeError em forge-mutante:615. Reescreva o M5 como troca única (ou 2 mutantes de string) num PR na develop antes da promoção (S1)
- A2 (recomendado) bin/forge-mutante:615 · `por_que_nao_cobre` não aceita o mutante de várias trocas (#846). Trate a lista (cada par) e faça um teste com spec de `de` em lista junto de Python de controle no diff, para a próxima base não cair de novo

## Sondas
- S1 · python3 -I <main>/tests/catraca.py --raiz <cópia em d2e949a4> --base origin/main --head HEAD, com tests/ e bin/ da origin/main · espera: rc 0 ou 1 com motivos da catraca · obtido: rc=1, traceback AttributeError: 'list' object has no attribute 'encode' (bin/forge-mutante:615)

## Parecer
Reprovado. A marca está certa: as duas versões estão em 0.48.3, o CHANGELOG tem os 23 fragmentos e os fragmentos foram apagados. A leva é a do brief, e a lista de 9 PRs com o rótulo do dono cobre tudo o que a catraca acusa contra a `main`. O A1 trava a promoção: a catraca da base cai, e o check `catraca` dos PRs `develop` → `homolog` e `homolog` → `main` fica vermelho, mesmo com o rótulo.

O conserto mexe só na spec (dado da cabeça, lido pelo script da base) e entra na `develop` depois da marca. Quem decide se a promoção parte desse commit é o coordenador, com o E3.1. Na volta, revalido o delta.
