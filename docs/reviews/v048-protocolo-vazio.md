---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-protocolo-vazio
commit: 7e09b1b8ba8bd8b8667f405dde257b0aeef7f205
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (PR 995, 1ª rodada no head 7e09b1b8, E14.253)

Escopo: diff `a25d07ab..7e09b1b8` (um commit): `SEM_PROTOCOLO` de `hooks/conformidade.py`, teste irmão em `tests/test_conformidade_pareceres.py`, mutante novo `tests/mutantes/v048-protocolo-vazio.json`, texto do M32 de `tests/mutantes/v0481-f1p2-c1b2-4.json`, `docs/hooks.md` e o fragmento `changelog.d/v048-protocolo-vazio.md`.

- ci: 7e09b1b8ba8bd8b8667f405dde257b0aeef7f205 verde (run 46244614027, todos os jobs concluídos em sucesso)

## Achados
- A1 (bloqueante) hooks/conformidade.py:313 · Requisito não cumprido: o valor vazio não é lista vazia; o git a divide num nome "" e libera o transporte de nome vazio (A1 e S1/S2 da segurança, que cito sem refazer; S1 abaixo confirma o filho lançado). A correção que fecha é a do A1 dela (GIT_NO_LAZY_FETCH=1).
- A2 (recomendado) docs/hooks.md:77 · A oração ficou com o antecedente trocado: "`none` liberaria um transporte chamado `none`, que vence toda chave `protocol.*`" atribui ao transporte o que é da lista do ambiente; reescrever junto do A2 da segurança.
- A3 (recomendado) changelog.d/v048-protocolo-vazio.md:2 · "o vazio não libera nenhum" é desmentido pela S1; o fragmento deve descrever o mecanismo da correção final (sem busca preguiçosa).

## Sondas
- S1 · clone parcial, vcs="", alias.remote-="!touch M"; env -i GIT_ALLOW_PROTOCOL= git -c protocol.allow=never cat-file -e refs/remotes/origin/develop:x · espera: nenhum transporte lançado · obtido: filho lançado ("-c died of signal 11"); com GIT_NO_LAZY_FETCH=1 nada roda

## Parecer
Reprovado. A troca de `none` por vazio é pequena, coerente e bem testada para o caso `vcs=none` (teste irmão e o S9 existente rodados aqui: 2 testes, OK; mutante `C1B2-PROTOCOLO-VAZIO-M1` rodado com `bin/forge-mutante --processos 1`: morreu em `hooks/conformidade.py:313`). Mas o objetivo do item é "nenhum transporte", e o valor vazio libera o de nome vazio: o defeito do A6 só muda de nome (A1). Na minha sonda local (git 2.43) o git chegou a lançar o processo do transporte de nome vazio com `GIT_ALLOW_PROTOCOL=` e não o lançou com `GIT_NO_LAZY_FETCH=1`; a exploração com marca criada é a S1/S2 do parecer de segurança (`docs/security/v048-protocolo-vazio.md`, reprovado).

Para a volta: acrescentar `GIT_NO_LAZY_FETCH=1` ao `SEM_PROTOCOLO`, mantendo a lista do ambiente e a `SEM_TRANSPORTE`; teste do ramo de falha para `vcs=""` com `alias.remote-` e `vcs=none` com `alias.remote-none`, sem nada no PATH (A3 da segurança); mutante novo que remove `GIT_NO_LAZY_FETCH`, um por linha de guarda; comentário de `hooks/conformidade.py:311`, `docs/hooks.md:77` e o fragmento alinhados ao mecanismo (A2 e A3 acima). O texto do M32 também cita "vazio" como o que fecha e deve acompanhar.

Checklist de leitura (`docs/engineering/praticas.md`) no que o diff alcança: escopo do item respeitado; teste com subprocesso pelo `rodar` da fixture; commit único com mensagem clara; tamanho bem abaixo do teto (H1).
