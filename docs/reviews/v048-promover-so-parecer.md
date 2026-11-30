---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-promover-so-parecer
commit: 323343eaca2755d1ac8a9fe11bd056b1f20ae598
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 · passo 1c da promoção só com parecer (E14.714), 1ª rodada (E14.716)

Review independente do PR #1052 (rascunho) no head 323343ea. A base é d2e949a4. O diff muda `scripts/promover-homolog.py` (+6/-4), `tests/test_promover_homolog.py`, a spec `tests/mutantes/v048-promover-so-parecer.json` e o fragmento do changelog.

## O que foi lido e rodado
- Diff completo contra `origin/develop`. Também li a regra de documento livre do `bin/forge-check`: `PASTAS_LIVRES` (:223) e o laço de :410, que tratam como documento só o `.md` que não começa com `---` e só em `docs/devops/` ou `docs/security/`. Fora dessas pastas, `ler_frontmatter` (:258) recusa o `.md` sem frontmatter ou sem o `---` de fechamento.
- `python3 -m unittest tests.test_promover_homolog`: 48 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-promover-so-parecer.json` (rev 323343eaca27): M1 (:124) e M2 (:131) morreram.
- Na árvore de hoje, os únicos `.md` das 4 pastas sem frontmatter são `docs/devops/ci-tempos.md` e `docs/devops/prepush-falha-fechada.md`. Nenhum tem frontmatter sem o campo `parecer`.
- Sondas S1 a S4, abaixo, com o harness `Promover` do próprio teste e `--dry-run`, rodadas no head e na base (`git show origin/develop:scripts/promover-homolog.py`). A fonte foi restaurada depois.

## O ponto pedido: o teste que deixou de cobrir o `.md` sem frontmatter
Em parte, a mudança afrouxa a conferência. Ela não se limita a tirar da conta o que não é parecer.
- Em `docs/devops/` e `docs/security/`, um `.md` de texto livre que não começa com `---` sair da conta segue a regra que o `forge-check` já usa (`PASTAS_LIVRES`, E3.49). É o conserto pedido (S4).
- O `if campos is None` de :124 também abre outras portas. Em `docs/reviews/` e `docs/qa/`, todo `.md` sem frontmatter sai da conta (S1). Nas quatro pastas, sai também o parecer que abre com `---` e não fecha, porque o `frontmatter()` de :74 devolve None nesse caso (S2, S3). O `forge-check docs` trata os três casos como parecer malformado. A porta 1c, que é a última conferência antes da `homolog`, agora só os lista no stdout e sai com rc 0.
- O teste antigo usava `docs/security/d5b.md` com `# sem frontmatter`. Esse caso agora é mesmo documento livre, então a troca de entrada faz sentido. Faltou, porém, um teste que segure os casos que devem continuar barrando. Por isso nenhum mutante pega o afrouxamento.

## Achados
- A1 (bloqueante) scripts/promover-homolog.py:124 · `campos is None` tira da conta todo .md sem frontmatter lido, também em docs/reviews e docs/qa e o parecer com `---` sem fechamento nas 4 pastas; parecer reprovado passa a porta 1c (S1-S3; base rc 1). Só fora: devops/security e texto sem `---` no topo (PASTAS_LIVRES)
- A2 (recomendado) tests/test_promover_homolog.py:186 · com o A1, ponha testes de rc 1 para .md sem frontmatter em docs/qa, parecer sem `---` de fechamento em docs/security, e um mutante por metade da nova condição (pasta e `---`)

## Sondas
- S1 · harness Promover, `docs/qa/s.md` = `# QA reprovado\nparecer: reprovado\n`, `--dry-run` · espera: rc 1 (forge-check docs: sem frontmatter) · obtido: rc 0 (base: rc 1)
- S2 · harness Promover, `docs/reviews/s.md` = PARECER reprovado sem o `---` de fechamento, `--dry-run` · espera: rc 1 · obtido: rc 0 (base: rc 1)
- S3 · harness Promover, `docs/security/s.md` = parecer revisao-seguranca reprovado sem o `---` de fechamento, `--dry-run` · espera: rc 1 · obtido: rc 0 (base: rc 1)
- S4 · harness Promover, `docs/devops/s.md` = `# Tempos\n`, `--dry-run` · espera: rc 0 (o conserto) · obtido: rc 0 (base: rc 1)

## CI
- ci: pendente. O run 46412909774 do 323343ea foi substituído pelo do d68ca1a3 (parecer de segurança). Quando li, as partes 1/5 a 5/5 da suíte e a `bateria (python 3.14)` ainda estavam pendentes. Como o parecer é de reprovação, ele não depende do CI.

## Parecer
Reprovado por causa do A1. O conserto passa o caso pedido (S4), mas a guarda de :124 é mais larga que a regra de documento livre do `forge-check` e deixa passar parecer reprovado malformado nas pastas de review e QA e em qualquer pasta quando o `---` não fecha. Sugestão: tirar da conta só quando `str(Path(arquivo).parent)` está em `docs/devops` ou `docs/security` e o texto não começa com `---`, igual a `bin/forge-check:410`; o resto volta a `sem frontmatter` e para. O A2 é o teste e os mutantes desse ajuste. O resultado bate com o A1 do parecer de segurança (`docs/security/v048-promover-so-parecer.md`), a que cheguei por sondas próprias.
