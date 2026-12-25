---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-na-descoberta
commit: 4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.314 (PR 1781)

Aprovado, sem achados. O prazo da parte passa a valer também na descoberta dos testes. Estourado, a parte sai vermelha, encerra só o que ela mesma criou e anota apenas nome de arquivo no alfabeto seguro.

Gatilhos: CI/CD (execução da suíte e anotação do check; `scripts/suite-partes.py`, chamado pelos workflows).

- ci: 4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7 verde

## Achados

## Sondas

## Respostas às perguntas
1. **Encerrar os processos no estouro pode alcançar processo de fora da parte?** Não. Na descoberta, `matar_tudo([])` (`scripts/suite-partes.py:192`) não recebe grupo nenhum: os alvos são só os de `descendentes()`, a árvore que parte do próprio processo (`:113-130`). Os órfãos adotados (`:207`) são os que nasceram dessa árvore. A função de encerramento já existia e não mudou.
2. **A anotação publica texto vindo do repositório sem proteção?** Não. O único texto variável é o caminho do arquivo em `tests/`. Cada parte dele precisa caber inteira em letras sem acento, dígitos, `_` e `.`; fora disso, sai "arquivo não identificado" (`:183-184`). O rótulo vem de dois números já validados, e a linha ainda passa pelo escape e pelo limite de tamanho de `anotacao_de_falha`. Conteúdo de arquivo e mensagem de exceção não entram.
3. **O estouro pode virar verde?** Não. A saída com código 1 está num `finally` (`:197-198`), e vale mesmo se a montagem do texto falhar. Se o alarme dispara quando a descoberta termina, o `join` segura o fluxo até o processo sair.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Em relação à develop, o controle fica mais estrito: a descoberta, antes sem prazo, agora conta no mesmo total da execução. O valor do prazo não mudou, nenhuma conferência de completude saiu e nenhuma asserção de teste foi retirada. Fora do Actions, nada muda.

## Provas
- Sonda em pasta de brinquedo, com 12 estouros seguidos. Em todos, o processo solto pelo import em sessão própria foi encerrado. Dois processos vizinhos, um no mesmo grupo e outro em outra sessão, seguiram vivos.
- Na mesma sonda, com um nome de arquivo comum e dois fora do alfabeto seguro: sempre código 1, uma única linha de anotação e `FAILED (prazo)` no fim. Os dois nomes fora do alfabeto não apareceram na saída.
- `tests.test_suite_partes.PrazoDaParte`: 12 testes, `OK`, na cópia de revisão.
- Suíte (10 partes) e mutação da spec do diff: verdes no CI do commit revisado, rodada 51855935821.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda acima e os testes do diff. Suíte e mutação só no CI.
