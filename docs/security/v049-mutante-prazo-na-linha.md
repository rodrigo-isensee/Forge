---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-prazo-na-linha
commit: 9ec6abf279b3beec82f41ca523da2a216a34f43f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2115, PR 1477, E1.2099)

Escopo: `f7e2ddec..9ec6abf2` (cinco commits): `bin/forge-mutante` (sentinela `PRAZO_ESTOURADO`, parâmetro `estouro` do `rodar`, `motivo_sem_registro`, controle e mutante no `provar`), `tests/test_forge_mutante.py` (dois testes de `Execucao`), `tests/mutantes/v049-mutante-prazo-na-linha.json` (novo) e o fragmento do changelog. 1.ª rodada, lista completa, revisada numa cópia própria (`forge-copia clone --revisao`).

- ci: 9ec6abf279b3beec82f41ca523da2a216a34f43f verde

## Gatilhos
Gatilhos: nenhum item da lista do `R-SEGURANCA` (nenhum hook, workflow, regra nem caminho de `PROTEGIDOS`); parecer pedido pelo brief por `bin/forge-mutante` ser ferramenta de controle de prova.

## Achados

## Sondas

## Detalhe dos achados
**A frase nova pode mascarar um sem veredito como aprovado?** Não.
- Mutante (`bin/forge-mutante:1580-1583`): o teste `registro in (None, PRAZO_ESTOURADO)` só amplia o caso que já saía `sem veredito` com saída 2; o registro válido é lista de dicionários lidos do JSON, que nunca é igual a `None` nem ao texto do sentinela, então nada que antes ia ao veredito deixa de ir, e nada que antes era sem veredito passa a ir.
- Controle (`bin/forge-mutante:1558-1573`): o estouro vira o estado `"prazo"`, guardado pelo `Controles.obter` como os outros; qualquer estado diferente de `"ok"` sai `sem veredito` (o rótulo só é `controle vermelho` para `"vermelho"`) com saída 2. O estado `"prazo"` não cai no ramo `"ok"`, então o mutante não roda sobre um controle sem prova.
- A frase (`bin/forge-mutante:353-355`) é só sufixo de texto, montado de um inteiro já validado (`--prazo`), depois da classe; quem lê a saída por máquina (`scripts/placar-mutacao.py:33` e `:37`) casa o prefixo `<id> · sem veredito · ` e segue contando a linha em `sem-veredito`, e a linha do prazo não casa com a do teste declarado pulado. Conferido localmente com as duas formas da linha (com e sem `:linha`).
- Sinal e executor sem registro (`bin/forge-mutante:327-328` e `:348-349`) seguem devolvendo `None`; só o `TimeoutExpired` devolve o `estouro`, e o `raise` dos outros erros fica como estava (`:344`).
- Nada afrouxa: o `par_que_nao_sobrevive` (`bin/forge-mutante:1607`) chama o `rodar` sem `estouro`, recebe `None` no estouro como antes e sai `inválido` (saída 2). A falta da frase ali é legibilidade (o A1 do review), não caminho para aprovar; não vira achado de segurança.

**Testes e mutantes:** rodei localmente `Execucao.test_teste_que_estoura_o_prazo_sai_2_sem_veredito` (controle e mutante lentos, saída 2 com a frase) e `Execucao.test_processo_que_cai_e_sem_veredito_nunca_morreu_e_os_outros_seguem` (executor do mutante que cai: saída 2, sem a frase): ambos verdes. Os cinco mutantes de `tests/mutantes/v049-mutante-prazo-na-linha.json` guardam o retorno do estouro, o estado do controle, a frase só no estouro, a frase ausente no executor sem registro e o desvio do mutante lento; a morte deles é a do CI do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e testes locais com a biblioteca padrão; varredura de segredo não se aplica (o diff não traz configuração nem credencial). A suíte inteira é a do CI do PR 1477.
