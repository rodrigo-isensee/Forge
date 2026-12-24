---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-em-lote
commit: 710a937dc4041ea791b110fe97d42df7796db9e1
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, etapas conferidas lidas em lote (E900.87, PR 1745)

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`)

## Achados
- A1 (bloqueante) tests/mutantes/v0432-integracao-2.json:121 · a mutação desta spec, que o PR edita, terminou vermelha no CI do head (código 2, 16 min): a prova que o PR declara para as duas guardas reancoradas não existe. Corrigir a spec até a rodada sair verde.
- A2 (recomendado) tests/mutantes/v052-arquivar-em-lote-2.json:81 · a justificativa do equivalente é falsa: com `git replace`, o grafo pode ter ciclo (visto em repositório de brinquedo), e é a subtração que faz o laço acabar. Trocar o `equivalente` por um teste com ciclo. O código do head está certo.

## Sondas
- S1 · gh pr checks 1745 · espera: mutação da v0432-integracao-2.json verde no head 710a937dc · obtido: fail, "Process completed with exit code 2"

## Parecer
Reprovado só pelo vermelho do CI (A1). No código do `bin/forge-check` não achei defeito.

afrouxamento real: não. Comparei a função da base (`d744a265c`) com a do head em repositórios de brinquedo: 425 comparações, 413 iguais, 12 em que o head fecha menos e nenhuma em que fecha mais. As 12 são `Branch:` que não é o nome exato de uma branch (`x~1`, `x^{commit}`, `x@{0}`, nome no formato do `describe`, tag chamada `refs/heads/...`): a base aceitava, o head não.

**G1 a G5**

| Condição | Estado | Código | Sonda |
|---|---|---|---|
| G1, a local vence a `origin`, pelo nome completo | cumprida | `bin/forge-check:9946` | local e `origin` com o mesmo nome e shas diferentes: só valem os commits da local; tag com o nome da branch não conta |
| G2, só conta o commit listado na própria linha | cumprida | `bin/forge-check:9957` | saída do `rev-list` cortada em vários pontos, com código zero: 345 respostas, nenhuma a mais |
| G3, todos os pais, sem recursão, um conjunto por branch | cumprida | `bin/forge-check:9955` a `bin/forge-check:9957` | merge de três pais e 25 grafos sorteados, com merges de até três pais: iguais à base |
| G4, git que falha não fecha etapa nova | cumprida | `bin/forge-check:9943` e `bin/forge-check:9948` | commit ausente na ponta e no meio: igual à base; prazo esgotado sobe e o pedido não muda (`test_prazo_esgotado_no_lote_sobe_e_o_pedido_nao_muda`) |
| G5, shas pela entrada, nunca nomes | cumprida | `bin/forge-check:9947` | branches `--all`, `--not`, `*`, `^develop` e nome de 40 dígitos hexadecimais: nenhuma vira opção nem padrão |

**Alguma etapa é arquivada sem entrega conferida e hoje ficaria aberta?** Não achei caso. Quando o lote responde, a ref existe com aquele nome exato e o commit é o mesmo que a leitura antiga acharia. Quando não responde, vale a leitura antiga, que o PR não muda. Também deram igual à base: ref vazia, simbólica solta ou que aponta para tag ou para arquivo, clone raso, enxerto, `git replace` no meio e na ponta, e ciclo por `git replace`. A entrega continua cobrindo só os selos acima dela (`bin/forge-check:9991`).

**E com refs trocadas no meio da leitura?** Vale a foto do `for-each-ref`. Movi, troquei e apaguei a branch entre os dois comandos: nos três casos só contou o commit que estava nela na foto. O commit novo não entra e a etapa dele fica aberta até a próxima leitura.

**Saída cortada com código zero:** cortei as duas saídas a cada três caracteres. Nenhum corte fechou etapa a mais. No `for-each-ref`, o corte no meio de uma linha dá erro antes de qualquer escrita.

**Specs antigas e guardas** (conferidas à mão, sem rodar mutante aqui)
- `v047-proximo-por-etapa.json`: as trocas seguem na mesma guarda, com o texto novo, e a rodada do CI está verde. A da branch sem head mudou de teste com razão: a branch sem ref agora sai do lote, e o teste novo é o que ainda chega à leitura uma a uma.
- `v0432-integracao-2.json`: as duas trocas seguem na mesma guarda, mas a rodada do CI está vermelha (A1). O código 2 quer dizer que a prova não valeu (controle vermelho, mutante inválido ou sem veredito), não que um mutante sobreviveu sozinho. Causa provável, não confirmada porque não li o log: `docs/qa/v049-proximo-entregue-palavra.md:38` já registrou controle vermelho nesta spec, por causa do módulo `tests.test_forge`, que ela cita em quase todos os mutantes.
- Isenta retirada: certa. O trecho dela já não existe em `bin/forge-check`, nem na base.
- Specs novas: cada troca muda a resposta ou a contagem que o teste citado confere, e as duas rodadas do CI estão verdes. A exceção é a declarada equivalente (A2).

**Testes rodados aqui:** `tests.test_forge_check_git_em_lote` (31, OK) e `tests.test_proximo` (44, OK). No CI do head, a suíte inteira está verde; o único vermelho é o de A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, testes do diff e comparação local; o log do CI não foi lido, só o resultado e as anotações.
