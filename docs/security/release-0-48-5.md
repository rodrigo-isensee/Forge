---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: c8f1c8a9142cee9106076055c75e647289397a67
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: release-0.48.5, revalidação pelo delta (E2.16)

Volta por delta do parecer aprovado em 8a78d8d0 (as rodadas anteriores, E2.4 e E2.12, estão no git). Delta lido: 8a78d8d0..c8f1c8a9. É o merge 692ed7a8 da develop 917bb31f com #1067, #1085, #1092 e #1093, cada um com parecer de segurança aprovado em `docs/security/` (`v048-fixtures-libera-velhas`, `v048-suite-10-partes`, `v048-decisao-busca`, `v048-regra-na-hora-da-decisao`), mais o commit c8f1c8a9, que anexa os quatro fragmentos à seção 0.48.5 do `CHANGELOG.md`.

- ci: c8f1c8a9142cee9106076055c75e647289397a67 verde

## Gatilhos
Gatilhos: no delta, `.github/workflows/ci.yml`, `bin/forge-check`, `scripts/ci-reaproveita.py` e `docs/regras/R-DECISAO.md` (todos já revisados nos PRs de origem); na leva contra a main, os mesmos da 1.ª rodada.

## O que foi conferido
- `forge-check parecer delta docs/security/release-0-48-5.md`: sem o que veio da base, "delta: nenhum arquivo do domínio mudou", "revalida: não". Mesmo assim li o diff do domínio, que vem da develop: `ci.yml` só troca 5 por 10 partes (sem mudança em `permissions:`, `uses:`, segredos nem gatilhos); `bin/forge-check` acrescenta a busca antes de perguntar em `cmd_anotar` (só recusa ou avisa, nada afrouxa) e passa `JOBS_DO_AGREGADOR` para as 10 partes, então a entrega exige mais checks, não menos; `scripts/ci-reaproveita.py` conta 11 jobs verdes; `bin/forge-testes` só lista o teste novo. Em `docs/regras/R-DECISAO.md`, "usuário" vira "dono" e entra "a que muda regra vira PR na hora".
- `tests/config.json`: uma linha só, que acrescenta o invariante "a que muda regra vira PR na hora". Nenhum sai (a linha com `-` é a vírgula).
- Rótulos: pelo `gh pr view`, #1085 e #1092 têm `afrouxa-regra`, e #1067 e #1093 não têm. A seção "Regras afrouxadas" do corpo do PR 1091 (lista em texto, não tabela) cita 10: #1060, #1063, #1070, #1071, #1072, #1076, #1082, #1086, #1085 e #1092. Pelo `gh pr view`, os 10 têm o rótulo. Na lista dos PRs mesclados na develop com o rótulo, depois da 0.48.4 vêm exatamente esses 10; o anterior, #1057, já está na main (`git merge-base --is-ancestor`).
- Catraca da main (`tests/catraca.py --modo regras --base origin/main --head c8f1c8a9`, eventos simulados por `--eventos`, `--ultimo-push` e `--execucoes`, sem API). Sem o rótulo: rc 1 e 14 violações. São as 6 da rodada anterior mais 8 testes de #1085 com o valor esperado trocado: `tests/test_ci_local.py`, 3 testes, e `tests/test_suite_partes.py`, 5 testes, todos de `FiacaoDoCI`. Li os 8 no diff, e só trocam 5 por 10 partes; o teste novo ainda proíbe sobra de `/5`. Com o rótulo `afrouxa-regra` do dono aplicado depois do último envio: rc 0 e as 14 liberadas. Os avisos de valor esperado trocado não barram.
- CI do Revisar-sha: o run CI 46609614508 (`pull_request`, headSha c8f1c8a9) deu `success`, com 18 jobs em success: as 10 partes da suíte, as baterias, `instalação (python 3.14)` e `bateria (espera parecer)`. Os 5 pulados são os jobs só de push na develop. O run Catraca 46609614613 também deu `success`. Os commits depois de c8f1c8a9 (edb8f4e2, c32a20a5, e9af6b27) só mudam pareceres de devops, QA e review.

## Detalhe dos achados
Sem achado novo. As três recomendações da 0.48.4 seguem abertas, fora do delta (G1.2) e não exploráveis aqui: `tests/catraca.py:48`, `scripts/promover-homolog.py:127` e `templates/projeto/docs/engineering/identidade-agentes.md:5`. Continuam como cartão do tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O PR da main continua precisando do rótulo `afrouxa-regra` do dono, aplicado depois do último envio (`docs/regras/R-CONFORMIDADE.md`; ADR 0008, `docs/adr/0008-governanca-de-contribuicoes.md`). Ferramentas usadas: git, `gh`, `tests/catraca.py` e `forge-check parecer delta`. Seguem fora do PATH, como lacuna já registrada: o varredor de segredos dedicado, o auditor de dependências, o SAST, os analisadores de workflow e o varredor de imagens.
