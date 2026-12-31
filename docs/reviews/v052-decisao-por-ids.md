---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-decisao-por-ids
commit: d837a3c45c6aab150922e1700fc3cd4bbbc965a5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, decisão do dono por IDs de itens (PR 2035)

## Achados
- A1 (recomendado) bin/forge-check:6318 · na volta 2, a referência do item citado só no Entregar original some: a volta lê o Entregar da volta 1, que não repete o item (reproduzido: 1 referência na volta 1, 0 na volta 2). A linha `decisões:` com o hash do bloco continua
- A2 (recomendado) bin/forge_decisao_ids.py:94 · a lista de referências não tem teto: 40 decisões com `itens: todos` somam 6.640 caracteres (reproduzido), e o brief acima de 10.000 é recusado na conferência. Hoje nenhuma decisão do pedido v052 gera referência

## Parecer
Aprovado. Nenhum bloqueante. Lido o diff inteiro contra a develop 585669e0b5f10e409f4be23f7d4798d2228fb160.

- ci: d837a3c45c6aab150922e1700fc3cd4bbbc965a5 verde

afrouxamento real: não. Nenhuma recusa sai nem muda de condição: `decisoes_aplicaveis` está intacta, a referência só acrescenta linhas ao brief, e a conferência ganha um aviso que não reprova. O rótulo é pedido porque `bin/forge-check` é arquivo protegido.

### O que foi conferido
- **ID inteiro, subitem e faixa:** `OP2` casa com `OP2.1` e não com `OP21`; `E900.12` não casa com `E900.1244`; `OP2 a OP5` casa com `OP3.2`. Executado com a linha no formato que o `anotar --contexto` grava.
- **Nenhuma decisão que já entrava sai:** `com_itens` mantém toda decisão de `aplicaveis`, e a cópia literal delas não mudou. O teste compara etapas, branches e textos, com um mínimo de comparações afirmado.
- **Frase comum:** `"a tabela de 15 itens: sim"` não vira campo. No pedido v052, 14 das 186 decisões têm a palavra seguida de dois-pontos, e nenhuma gera referência no Entregar dos 200 briefs mais recentes.
- **Conflito com o PR 2031:** no `montar_brief` ficaram a chamada com `entregar` e a linha `tamanho.linhas_da_folga`, inteiras e na ordem. É o único trecho em que o merge difere dos dois pais em `bin/forge-check`.
- **Entrada longa:** seis entradas repetitivas de 35 mil a 100 mil caracteres foram lidas em até 0,04 s cada.
- **Tamanho:** 115 linhas acrescentadas em `bin/`, dentro do teto por item.
- **Testes:** `python3 -m unittest -q tests.test_decisao_por_ids`: 21 testes, OK. As três specs de mutação do diff passaram no CI.

### Sobre os achados
Os dois ficam como recomendados: a referência é um auxílio, e o brief segue apontando para o bloco inteiro de decisões do pedido, que continua valendo. Nenhum dos dois retira algo que existia antes deste PR.
