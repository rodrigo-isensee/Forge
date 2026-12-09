---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-pr-create-sem-dica
commit: dcf9530b760e48b85bc96aa30ec985c33c762999
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1126, PR 1354, GH-DICA-EVENT-LISTEN parte bin/forge-fechar)

- ci: dcf9530b760e48b85bc96aa30ec985c33c762999 verde

## Achados
- A1 (recomendado) tests/test_fechar_pr_create_sem_dica.py:17 · o comentário diz "como o gh a imprime", mas a dica real do gh atual começa por "hint: if you need to wait..." (visto no gh pr checks 1354); a criar_pr não filtra por texto, então não muda o veredito; ajustar o texto ou o comentário.

## Parecer
Aprovado no head dcf9530b.

- **Descritores:** em `bin/forge-fechar:376`, `{ erro_gh="$("$gh" pr create "$@" 2>&1 1>&3 3>&-)"; } 3>&1` aplica `2>&1` antes de `1>&3`: o stderr do gh vai a `erro_gh` e o stdout (a URL) ao fd 3, cópia do stdout de quem chama, ou seja, o `$(...)` do chamador. O fd 3 é fechado para o gh e restaurado ao sair das chaves; é o mesmo padrão já usado em `bin/forge-fechar:1069`. A URL nunca se perde: o teste do caminho feliz lê `PR #7 aberto: .../pull/7`, e o teste de saída com duas URLs ou sem `/pull/<n>` mostra que a recusa do número continua igual.
- **rc 0 descarta todo o stderr:** nos quatro chamadores, `--title` e `--body` vêm sempre preenchidos e `--head` é explícito: o gh não pergunta nada nem envia a branch. No stderr com rc 0 sobram só a dica, o aviso de versão nova do gh e avisos de árvore local, e nenhum deles muda o que o script confere em seguida (URL única com número, head do PR contra o sha conferido no passo 2, checks e rótulo). Não esconde nada de que o fluxo dependa. A promoção (P5, V5) não lê esse stderr.
- **rc diferente de 0:** `bin/forge-fechar:377` imprime o stderr inteiro em `>&2` antes do `return`; o `|| die` do chamador vem depois. O teste confere o erro e a dica no stderr e no log, nessa ordem, antes de "parou no passo 3".
- **Os quatro create:** P5 (`:1878`), V3 (`:2062`), V5 (`:2094`) e passo 3 (`:2439`) passam pela `criar_pr`. O teste que percorre o script exige um só `"$gh" pr create` executado, o da função, e no mínimo 4 chamadas `$(criar_pr `; as linhas que só imprimem (`rodaria:`, `passo 3 ...`) ficam fora.
- **AR-12:** a linha do `rodaria:` do V3 (2053 na base, 2061 no head) está intacta; o `de` de `tests/mutantes/v0480-d4-corte-contador-3.json` continua batendo. Nenhuma outra spec de `tests/mutantes/` cita as linhas trocadas.
- **Afrouxa regra?** Não. Nenhum teste nem invariante sai (o diff só acrescenta em `tests/` e não toca em `tests/config.json`), e nenhum portão nem `die` muda de condição.
- **Tamanho (H1):** +12 −4 no script, dentro do teto; um comportamento só. `bin/forge-testes` ganha o módulo novo no mapa de `bin/forge-fechar`.

Provas locais (cópia própria, `FORGE_SUITE_PROCS=1`, um módulo por vez): `tests.test_fechar_pr_create_sem_dica` com 6 testes OK; `tests.test_fechar_pr_numero` com 13 testes OK; `bin/forge-mutante tests/mutantes/v049-fechar-pr-create-sem-dica.json`: os três mutantes mortos (guardas em `bin/forge-fechar:376` e `:377`); `shellcheck bin/forge-fechar` rc=0. CI do PR 1354 no head: todos os checks verdes, menos `bateria (espera parecer)`, que espera este parecer.
