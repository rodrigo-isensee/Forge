---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 · corte C1, o --do-pr só prova a develop com o selo suíte inteira (PR 1583, E1.2927, revalidação)

## Parecer
**Aprovado.** Esta é a revalidação no head `1aa9ec6d`, e só o delta foi lido. O `forge-check parecer delta docs/reviews/v049-c1-selo-suite-inteira.md` dá o intervalo `5d75e5b7..1aa9ec6d`. No domínio do review entram `scripts/arvore-testada.py` (+5/-1), `tests/mutantes/v049-c1-selo-suite-inteira.json` (+20) e `tests/test_arvore_testada.py` (+12). Os achados A1 a A4 da 1.ª rodada eram recomendados e ficam como estavam. Nenhum bloqueante novo apareceu fora do delta.

**O delta (volta E1.2919).** O `if selo:` que saiu na 1.ª rodada vira duas guardas em `bateria_do_run_do_pr`:
- `type(selo) is not str` reprova com "selo sem árvore" (`scripts/arvore-testada.py:228`);
- `not SHA.fullmatch(selo)` reprova com "árvore do selo fora do formato" (`:230`).

As duas ficam depois de `donos` e antes do passo do selo, para não quebrar o trecho que o mutante da v048 espera. O resto do delta é um comentário na linha da bateria do mesmo run.

**Mudança de comportamento (selo vazio e `None`).** No head aprovado antes, a função se comportava assim:
- Com `selo=None`, lançava `TypeError` em `NOME_DO_SELO + selo`.
- Com `selo=""`, aceitava um passo de nome igual só ao prefixo `suíte inteira, árvore testada `, sem árvore, e provava.

Agora os dois casos reprovam sem lançar, e uma árvore fora do formato de 40 hexadecimais também reprova. O único chamador, `scripts/arvore-testada.py:175`, passa `arvore`, que o `:157` já exige no formato `SHA`. Em produção, então, o selo chega sempre válido e nenhum caminho legítimo muda. As guardas são defesa em profundidade na fronteira da função e fecham o caso do selo vazio, que antes provava.

**afrouxamento real: não.** O delta só endurece: dois ramos novos de reprovação e nenhuma condição de aceite a mais.

**Testes e mutantes.** O teste `test_c1_4_selo_sem_arvore_no_formato_nao_prova` cobre três casos, cada um com o motivo exato: `None`, `""` com o passo só de prefixo e uma árvore de 39 caracteres com o passo dela. Ele também tem o controle positivo, a árvore no formato, que prova. A spec declara um mutante por guarda nova (`:228` e `:230`), e os dois apontam para esse teste. O `forge-mutante --cobertura --base 5d75e5b7` dá as duas linhas como cobertas. Rodados aqui, com 1 processo, os dois mutantes morreram: a guarda do tipo em `:228` e a do formato em `:230`. Rodei também `python3 -m unittest tests.test_arvore_testada`: 39 testes, OK.

Práticas: as mensagens seguem Conventional Commits em português, e o código do delta fica muito abaixo do teto H1.

- ci: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b verde
O run CI 50492013209 do head saiu success, com as 10 partes da suíte e as três specs de mutação do diff. O job `árvore já provada na develop` teve o passo `suíte inteira, árvore testada 44d30595…` em success. O vermelho é só a Catraca (50492013184), por R-CONFORMIDADE e o rótulo do dono, que não é achado.
- suíte: rc=0 módulos=tests.test_arvore_testada (39 testes)
