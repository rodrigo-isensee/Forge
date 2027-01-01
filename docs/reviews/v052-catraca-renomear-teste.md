---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-renomear-teste
commit: fd9faa6e08a38bbca96f8a03f34ca5eb86a5da46
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, teste só renomeado na catraca (PR 2038, E900.1403)

afrouxamento real: sim. O teste sem asserção à vista que só troca de nome, com o mesmo `def` na mesma classe do mesmo módulo, deixa de pedir o rótulo. É o que o item 7c de 30/12 aceita. O rótulo segue necessário e é do dono.

## Parecer

Aprovado, sem bloqueante. Li o diff inteiro contra a develop `7b8e773c` (5 arquivos).

- **Alcance:** o par pelo corpo só é tentado quando não há par pelas asserções. Ele exige o mesmo módulo, a mesma classe, o mesmo `def` (corpo, argumentos, decoradores, `async`) e nenhuma perda em `afrouxamentos`. Cada nome novo serve a um apagado só. Erro de profundidade na comparação mantém a recusa.
- **Teste existente alterado:** `test_renomeado_sem_assercao_barra_e_com_ajudante_passa` afirmava a recusa que a decisão 7c retira. A entrada agora muda também o corpo, e o resultado esperado é o mesmo de antes.
- **Guardas:** 9 mutantes declarados para as condições novas, e o job de mutação está verde no head.
- **Tamanho:** 22 linhas a mais em `tests/catraca.py`, um comportamento só. Fragmento do changelog presente e fiel ao código.

## Comparação do head com a base

Script próprio, com commits reais no repositório de teste e `perdas_dos_testes` das duas versões:

| Mudança | Head | Base |
|---|---|---|
| só o nome | passa | barra |
| apagado; sem o prefixo `test_` | barra | barra |
| renomeado e esvaziado; renomeado com `skipTest` no corpo | barra | barra |
| nome e valor juntos (`1` por `2`; `1` por `True`) | barra | barra |
| nome e decorador tirado; nome e argumento a mais | barra | barra |
| renomeado para dentro de `if False:` | barra | barra |
| classe renomeada | barra | barra |
| ajudante local vazio que encobre o de fora, sem renomear | passa | passa |
| o mesmo, com o teste renomeado | passa | barra |
| `nome = None` depois do `def`, sem renomear | passa | passa |
| o mesmo, com o teste renomeado | passa | barra |

As linhas em que só o head passa, fora a primeira, não abrem caminho novo: a base já aceita a mesma anulação sem trocar o nome. A limitação é anterior a este diff.

## O A1 do QA

O custo quadrático em `tests/catraca.py:885` procede pela leitura: `so_renomeado` refaz o `ast.dump` dos dois lados a cada candidato. Não refiz a medição dele. Segue recomendado: o efeito é demora num caso sintético, sem deixar passar teste apagado. Não o repito como achado.

## Testes e CI

- `python3 -B -m unittest -q tests.test_catraca_renomear_teste tests.test_catraca.TestesAfrouxados tests.test_catraca.AssercaoNoAjudante`: 45 testes, OK.
- `gh pr checks 2038`: suíte, instalação e mutação verdes no head; pendentes só os que esperam parecer ou rótulo.

- ci: fd9faa6e08a38bbca96f8a03f34ca5eb86a5da46 verde
