---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-rascunho
commit: 9d02425e10df2df95f6bc4607d87284ae0519ce0
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048, o vigia por comando (E14.1501)

Escopo: o diff de `fc910564..9d02425e` (E14.1495): `bin/forge-vigia` (135 linhas, dentro do teto H1), `tests/test_forge_vigia.py` (31 testes), duas specs de mutantes, fragmento em `changelog.d/`, linha em `docs/indice-forge.md` e uma frase em `skills/briefs-e-conferencia/autor-ate-o-merge.md`. Requisito: a linha E14.1495 do pedido (cobrir os 20 ataques de `docs/security/vigia-ataques-0312.md`).

ci: PR #1152 em rascunho, head `dfbaed46` (descendente só com `docs/security/`); run em andamento na leitura, com `bateria (pareceres)` e `catraca (conferência)` vermelhos à espera de parecer. Sem CI verde do head; a reprovação vem do A1, não do CI.

## Achados
- A1 (bloqueante) bin/forge-vigia:85 · requisito C2 do documento de ataques não cumprido: o teto de 100 conta os PRs de fork antes do filtro `do_time` (:88); a fixture da spec (300 PRs, 250 de fork) dá fim=erro sem escrita em toda volta. O teste de :440 usa 90 forks. Mesmo defeito do A1/S1 da segurança.
- A2 (recomendado) bin/forge-vigia:9 · a docstring diz que toda leitura vem antes da primeira escrita, mas a releitura de cada candidato (:104-108) vem depois da escrita do anterior; erro na releitura do 2.º sai com fim=erro e uma escrita feita. Ajustar o texto (a releitura por candidato é o D1).

## Parecer
Reprovado pelo A1. O resto confere: a única escrita é `gh pr ready <n> --undo` com `argv` fixo e número inteiro (B1, B6), o veredito vem só de `forge_pareceres.vigentes` (A1 a A4 do documento de ataques), a releitura de head, base, estado e reprovado precede cada escrita (D1, D2), saída só em forma fechada (B5), prazo total com `SIGALRM` e `timeout` em cada `gh` (C3). Código legível, funções curtas, sem duplicação com `forge_pareceres`.

A1: o C2 pede o filtro por repositório na consulta, e o teste da spec com 300 PRs dos quais 250 de fork; o código corta pela lista bruta (`len(prs) >= TETO_PRS`), e qualquer conta com 99 PRs de fork no repositório público trava o vigia (fim=erro em toda conferência), que deixa de voltar a rascunho o reprovado do time. Sugestão: filtrar na consulta (por exemplo `--base develop` e uma busca `-is:fork`/GraphQL com `isCrossRepository`), ou aplicar o teto depois de `do_time` lendo uma lista que se prove completa; e o teste com a fixture da spec. Bloqueia por requisito do pedido (E14.1495 manda cobrir os 20 ataques) com gatilho de terceiro.

Verificações rodadas por mim: `python3 -m unittest tests.test_forge_vigia`: 31 testes, OK (145 s). `bin/forge-mutante --cobertura --base fc910564`: toda guarda do diff coberta por mutante declarado. `bin/forge-mutante --conferir --base fc910564`: trecho de cada spec no lugar. Mutantes das duas specs: não rodados até o fim (a rodada abortou quando este parecer entrou na árvore); a reprovação não depende deles, e a volta os roda pelo autor com `--base 9d02425e`.

Na volta, o A2 da segurança (`-R` do `origin` nas leituras) entra com o A1 se a segurança o incluir; o A2 deste parecer vira cartão depois do merge.
