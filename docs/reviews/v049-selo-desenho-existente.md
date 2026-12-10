---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-desenho-existente
commit: 04a261e569d95c25b073358d0d68720b9229697e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
escopo: incremental
---
# Review: v049 (selo do desenho existente, revalidação E1.1361)

Escopo: PR 1382, só o delta `e9e60461..04a261e5` (voltas E1.1332 e E1.1350), lido por `forge-check parecer delta docs/reviews/v049-selo-desenho-existente.md`: no domínio `bin/forge-check`, `tests/test_selo_desenho_existente.py` e as 3 specs `tests/mutantes/v049-selar-desenho-existente*.json`. A 1.ª rodada (E1.1324, head e9e60461) segue valendo para o resto.

- ci: 04a261e569d95c25b073358d0d68720b9229697e verde
- run 48556623322 (headSha conferido): suíte 10/10, instalação, verificações longas, passos, teto de pulados e catraca (conferência) verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo
- mutação: não rerrodada; a oficial do head (`/root/.forge-contrib/mutante-1382.log`, rev 04a261e569d9) dá rc=0, 19 de 19 mortos, incluso o novo da pasta-link

## Achados
- A1 (recomendado) bin/forge-check:10474 · `desenho_do_entregar` só tira os prefixos de `RAIZES_DE_BRIEF`: o Entregar com o caminho absoluto da cópia dá None e a premissa não roda. Normalizar também contra a raiz e a cópia principal (mantido da 1.ª rodada).
- A2 (recomendado) bin/forge-check:10508 · com `ids` vazio (etapa sem ID do quadro) o laço ainda lê os desenhos; sair cedo com `if not ids: return saida` depois de `cartoes_do_cobre` (mantido; a leitura agora é um por vez).

## Sondas

## Parecer
Aprovado. Delta lido:
- E1.1332 (A1 da segurança): `desenhos_existentes` pula a pasta de desenho cuja `realpath` sai da base (`bin/forge-check:10484`), com mutante declarado em `tests/mutantes/v049-selar-desenho-existente-3.json` e teste do ramo de falha (`test_t6_pasta_de_desenho_que_e_link_para_fora_nao_e_lida`: pasta-link para fora com cartão citado não reprova). A leitura passa a ser um desenho por vez, sem a lista com o texto, e a dispensa por citação vem antes da leitura (o desenho citado nem é lido). O comportamento é o mesmo de antes; os mutantes das guardas movidas foram reancorados nas linhas novas e morrem no log oficial.
- E1.1350: sai o filtro `rel not in proprios`. É inalcançável: o próprio desenho vem de um caminho do `## Entregar`, que está em `citado`, então a dispensa pelo nome já o pula antes; o mutante dele era equivalente e sai junto. `proprios` segue como porta de entrada da função, e a docstring continua certa.

Só aperta o selo; nada afrouxa (`R-CONFORMIDADE`). Commits limpos, Conventional Commits em português, um propósito cada. A1 e A2 seguem recomendados e viram cartão depois do merge.
