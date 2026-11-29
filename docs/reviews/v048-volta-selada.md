---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-volta-selada
commit: 4ce6a7870abfac9df050563574b532ee4c9aad3b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (melhoria/v048-volta-selada, #1013, E14.398)

Revalidação (voltas 1 e 2) no head 4ce6a787, só o delta desde o 7b748f75 (1.ª rodada, reprovada pelo A1), sem o que veio da develop no merge df4e8c64. Item E14.374 (BRIEF-VOLTA-CONTA-SEM-SELO), correções E14.385 e E14.396.

- ci: 4ce6a7870abfac9df050563574b532ee4c9aad3b verde
- delta lido: `forge-check parecer delta docs/reviews/v048-volta-selada.md` (intervalo 7b748f75..4ce6a787): `bin/forge-check:4894-4910` e `:5105-5122`, `bin/forge-testes:168` (+1 -1), `changelog.d/v048-volta-selada.md:2`, `tests/mutantes/v048-volta-selada.json:24-67`, `tests/test_brief_volta_selada.py:61-96`. Os outros trechos de `bin/forge-testes` que a ferramenta listou (AFETADOS-LOCAIS, `modulos_do_teste`) vêm da develop (#1012; `git diff df4e8c64 4ce6a787` só tem a linha do mapa) e ficam fora.

## O que o delta faz
- `bin/forge-check:4894` `voltas_da_branch`: conta o brief pelo nome entre os selos do pedido, sem exigir o sha256; o selado editado depois segue contando como volta e como sucessor (falha fechada, A1 da segurança). Lê só os 4096 bytes do cabeçalho.
- `bin/forge-check:5108` `conferir_volta`: o `Volta-de:` para brief nunca selado (nome e sha256 do anterior fora do Histórico) reprova com `Corrigir:`, como no `gerar` (meu A2 da 1.ª rodada, A2 da segurança); os selos são lidos uma vez e passados à contagem.
- `bin/forge-testes:168`: `test_brief_volta_selada` no mapa `FORGE_CHECK` (meu A1 e o do QA).
- `tests/test_brief_volta_selada.py`: 2.ª metade de `test_selo_com_outro_sha_nao_vale` invertida (o rascunho com selo de outro sha agora conta: `já tem volta`); `test_volta_selada_editada_segue_contando` (sonda S1 da segurança) e `test_conferencia_recusa_anterior_nunca_selado` (S2).
- Mutantes: M4 realinhado (o mutante reintroduz o sha na contagem), M5 com trecho único, M7 novo para a guarda da conferência; changelog cita o E14.385.

## Checklist (leitura)
1. Escopo: só os três consertos pedidos; o mérito aprovado na 1.ª rodada (gerar recusa anterior não selado, sha exigido do anterior em `gerar_volta`) segue igual.
2. R-QA: `real = max(n, n_anterior + 1, voltas + 1)` agora conta também o selado editado; editar uma volta selada não zera a contagem (provado pelo teste da S1). O anterior continua exigindo o sha (`selado()` intacto em `gerar_volta` e na conferência).
3. Guardas mudadas: duas linhas de guarda (4902 e 5109), um mutante por linha (M4, M7), cada uma com teste de comportamento do ramo de falha; o M2 segue na 4902.
4. Teste de ausência: a 2.ª metade invertida de `test_selo_com_outro_sha_nao_vale` afirma a recusa específica (`já tem volta`), não só o rc.
5. Commits: Conventional Commits em português, um por conserto (fix do código, test do mutante, fix do mapa).

## Verificação
- CI do PR #1013 no head 4ce6a787 (run 46269587808, `headSha` conferido): concluído e verde em todos os jobs, as cinco partes da suíte incluídas.
- `python3 -m unittest tests.test_brief_volta_selada`: 9 testes, OK. `tests.test_testes_tocados.MapaDoForgeCheck`: OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-volta-selada.json`: M1, M2, M4, M5, M6, M7 morreram.
- `bin/forge-mutante --cobertura --base e4e7db5b`: guardas 4891, 4902, 4945 e 5109 cobertas pelas specs.

## Sondas

## Parecer
Aprovado. Os bloqueantes da 1.ª rodada estão resolvidos no delta: o A1 (mapa `FORGE_CHECK`) com a linha em `bin/forge-testes:168` e o CI do head verde; o A2 (conferência aceitava anterior não selado) com a recusa em `bin/forge-check:5108`, testada e com mutante. A correção do A1 da segurança (contagem pelo nome selado, sha só do anterior) é a correção mínima que eu já endossara; mérito revisto só no delta. O parecer da segurança sobre a S1 e a S2 fica com ela, sem refazer.
