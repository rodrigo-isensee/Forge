---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: 28d1f8e3d34600f620e6297ec65b69969f367485
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2272, PR 1501: pareceres.yml reexecuta o job de pareceres no evento status)

## Escopo lido
Diff `8790562b..28d1f8e3` (4 arquivos): `.github/workflows/pareceres.yml` (59 linhas, um comportamento, dentro do H1), `tests/test_pareceres_recalcula.py`, `tests/mutantes/v049-pareceres-recalcula.json` e `changelog.d/v049-pareceres-recalcula.md`. Lido junto o job `pareceres` de `ci.yml:641-772`. Pareceres citados, não refeitos: segurança aprovada (`docs/security/v049-pareceres-recalcula.md`) e devops reprovado (`docs/devops/v049-pareceres-recalcula.md`).

## Verificação
- `gh pr checks` do `commit:`: run 49449095479 concluído em success; suíte 10/10, instalação, verificações longas, mutação das specs do diff, teto de pulados e `bateria (pareceres)` verdes; só os jobs de push na develop pulados.
- Teste novo: `python3 -m unittest tests.test_pareceres_recalcula` com 8 testes, OK. `shellcheck -s bash` no `run:` extraído, sem aviso.
- `bin/forge-mutante --cobertura --base 8790562b`: 6 condições cobertas, rc 0. `bin/forge-mutante --conferir --base 8790562b`: rc 1, `id de mutante repetido` nos 6 mutantes da spec (A2).

## Leitura
1. **A1 do devops confirmado, com a prova do caso que motivou o item.** No #1438, o `parecer-review` foi publicado às 18:57 de 13/12 em `40f42137`, o commit de código. O head era `b2e984b2`, e o run 49129095584 do head foi reexecutado à mão (tentativa 3). Com o `pareceres.yml`, a busca por `head_sha=40f42137` devolve o run 49115066946, que é o velho. O `FILTRO_JOB` sobre esse run devolve o id 151083362225: o fluxo reexecutaria o run errado e deixaria o do head parado (sonda S1). No próprio PR 1501, o `parecer-devops` chegou em `28d1f8e3` quando o head já era `d87447b3`. O status cai no `Revisar-sha` (ADR 0019), e o `Revisar-sha` é ancestral do head sempre que outro portão já commitou. É o caso comum, não a borda. A correção proposta pelo devops (resolver o PR pelo `sha` e buscar o run por `pull.head.sha`) é a certa. O job do `ci.yml` já lê os statuses de todos os commits do PR (`ci.yml:715-720`).
2. **O teste fixa o defeito.** `tests/test_pareceres_recalcula.py:63` exige `head_sha=<sha do status>`, e o `gh` falso responde a qualquer `head_sha`. Esse falso é mais frouxo que a plataforma (checklist, item 12). A correção do A1 precisa do caso com o par ancestral/head (A3).
3. **Recomendados do devops e da segurança, conferidos.**
   - A2 (janela do rerun em andamento): procede.
   - A3 (concurrency): procede. Com `cancel-in-progress: false`, o pendente é cancelado por um mais novo, então o comentário de `pareceres.yml:17` está errado.
   - A5 (`if:` sempre verdadeiro no evento `status`): procede.
   - A6 (sem `actionlint` e `zizmor`): conferido aqui (`command -v` sem os dois).
   - A4 do devops, com A1 e A2 da segurança: procedem. O `gh` falso ignora o `--jq`. Rodei o `FILTRO_JOB` com `jq` real sobre os jobs de 4 runs reais e ele escolhe o job de pareceres, mas nenhum teste o roda.
   - Não repito esses achados abaixo; os cartões saem dos pareceres de origem.
4. **Mutantes.** A cobertura das guardas está completa pela ferramenta. A spec, porém, repete os 6 ids de outras specs do mesmo pedido, e a rodada única do pedido recusa id repetido (`bin/forge-mutante --help`, `--conferir`). O CI não pegou: a mutação das specs do diff passou.
5. **Desenho, permissões e custo:** sem objeção além das de cima, e alinhado com a segurança e com o devops: `actions: write` só no job, sem checkout, entradas por `env:`, e um POST. Commits em Conventional Commits em português; fragmento de changelog presente.

## Achados
- A1 (bloqueante) .github/workflows/pareceres.yml:51 · confirma o A1 do devops: o run sai do head_sha do status (o Revisar-sha, ancestral do head); no #1438 a busca por 40f42137 acha o run velho 49115066946 e reexecutaria ele, não o 49129095584 do head (S1). Buscar o PR pelo sha e o run pelo head do PR.
- A2 (bloqueante) tests/mutantes/v049-pareceres-recalcula.json:6 · `bin/forge-mutante --conferir --base 8790562b` sai 1: os 6 ids da spec repetem os de outras specs do pedido v049 (apoio-cpu-periodo-zero, brief-cache-modulo, brief-gerar-cache); a rodada única do pedido recusa. Renomear com prefixo próprio.
- A3 (recomendado) tests/test_pareceres_recalcula.py:63 · o teste exige head_sha igual ao sha do status, e o gh falso aceita qualquer head_sha: ele fixa o defeito do A1. Na correção, o caso com status no ancestral e run só no head.

## Sondas
- S1 · gh api -X GET repos/<repo>/actions/workflows/ci.yml/runs -f head_sha=40f42137… -f event=pull_request -f per_page=1, e o FILTRO_JOB nos jobs do run achado · espera: run 49129095584 (head b2e984b2 do #1438) · obtido: run 49115066946, job 151083362225
- S2 · bin/forge-mutante --conferir --base 8790562bdc5ed1c806bba4ffb844e6499a2cd4a9 · espera: rc 0 · obtido: rc 1, id de mutante repetido nos 6 mutantes da spec

## Parecer
Reprovado. A1 é defeito provado no caso que motivou o item: o fluxo reexecuta o run do commit revisado, não o do head do PR. A2 é a saída da ferramenta de mutantes, com correção trivial. A3 vai junto com a correção do A1. Os recomendados do devops e da segurança ficam como estão nos pareceres de origem. Arquivo protegido em `.github/workflows/`: o rótulo `afrouxa-regra` continua do dono depois do último push.

- ci: 28d1f8e3d34600f620e6297ec65b69969f367485 verde
