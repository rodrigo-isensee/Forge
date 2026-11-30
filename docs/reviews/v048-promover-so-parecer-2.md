---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-promover-so-parecer-2
commit: 5b07a138b2752630f77bbc349a29bac4edbaa06a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 · conserto do passo 1c da promoção (E14.725), 1ª rodada (E14.734)

Review independente do PR #1055 (rascunho) no head 5b07a138. A base é cb885d9a. O diff muda `scripts/promover-homolog.py` (+12/-3 de código), `tests/test_promover_homolog.py`, a spec `tests/mutantes/v048-promover-so-parecer-2.json` e o fragmento `changelog.d/v048-promover-so-parecer-2.md`. Teto H1 dentro.

## O que foi lido e rodado
- Diff completo contra a base. Comparei com a regra do `bin/forge-check`: `PASTAS_LIVRES` (:223) e o laço de :410 dispensam só o `.md` que não começa com `---`, e só em `docs/devops/` e `docs/security/`. O novo `if` de `scripts/promover-homolog.py:127` aplica a mesma condição, pasta e `---`, nessa ordem, antes do `frontmatter()`.
- `python3 -m unittest tests.test_promover_homolog`: 49 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-promover-so-parecer-2.json` (rev 5b07a138b275): M1 a M5 morreram, com um mutante para cada metade da condição (M1 para a pasta, M2 para o `---`).
- `bin/forge-mutante --cobertura --base cb885d9a`: as guardas de :127 e :136 estão cobertas.

## O ponto pedido: A1 e A2 do review e da segurança do PR 1052
- Os dois A1 estão resolvidos. Fora das pastas livres, o `.md` sem frontmatter volta a parar com `sem frontmatter`, e o mesmo vale para o parecer que abre `---` sem fechar, nas quatro pastas. O `test_sem_frontmatter_fora_da_regra_livre_segue_parando` refaz as sondas dos dois pareceres do #1052 como subtestes com rc 1: a S1 e a S4 em qa e reviews, a S2 e a S3 sem fechamento em reviews, security e devops, e a S2 e a S3 da segurança, com BOM e com linha em branco em reviews.
- Os dois A2 também estão resolvidos. O teste antigo virou o caso "com frontmatter, sem o valor", e o caso do documento livre de `docs/devops` (S4) tem teste próprio. Esse teste confere que ele aparece no stdout como "fora da conta" e que um parecer reprovado ao lado ainda reprova.
- O comportamento residual segue o `forge-check`. Em `docs/security` e `docs/devops`, um texto que começa com BOM ou com linha em branco antes do `---` vale como documento livre nas duas ferramentas. É a regra que o brief pediu (texto livre só ali e só sem `---` no início), não uma divergência.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:121 · o filtro ignora só os nomes com `_`. O `documentos()` do forge-check (:406) também pula o README.md, então um docs/reviews/README.md novo na promoção pararia aqui e passaria no forge-check. Pré-existente e fora do diff; vira cartão.

## Parecer
Aprovado no 5b07a138. A porta 1c agora tira da conta apenas o que o `forge-check` já trata como documento livre. Todo o resto continua parando, e cada metade da condição nova tem um mutante que morre. O A1 é recomendado: vem de antes deste diff e não devolve o PR.

O run do head foi cancelado pelos commits de parecer da segurança e do QA; no descendente, só `bateria (espera parecer)` estava pendente, à espera deste parecer.

- ci: 5b07a138b2752630f77bbc349a29bac4edbaa06a verde via 8eff3f44a667f66aa950e86cebd1b0752bbee658
- suíte: 5b07a138b2752630f77bbc349a29bac4edbaa06a rc=0 módulos=test_promover_homolog
