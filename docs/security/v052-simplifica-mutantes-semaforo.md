---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-mutantes-semaforo
commit: a6a2565ef798099bcec1ec377527563fdef5c42c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.618 (PR 1930)

Aprovado, sem achados. O diff cria um módulo de teste, acrescenta o nome dele a uma lista de `bin/forge-testes` e traz o fragmento do changelog. Nenhum arquivo de `hooks/` muda.

Gatilhos: nenhum (`bin/forge-testes` é caminho sensível, fora dos protegidos da catraca).

- ci: a6a2565ef798099bcec1ec377527563fdef5c42c verde

## Achados

## Sondas

## Respostas às perguntas
1. **O módulo toca o estado real da máquina?** Não. Ele roda as fixtures pela máquina que já existe em `tests/test_hooks.py`. Cada hook recebe um ambiente limpo (linha 639) com uma pasta de estado temporária e própria (`tests/test_forge.py:749`), e é nela que ficam a trava, a fila e a vez do `pesado`. As fixtures de carga livre, que leem o registro de projetos pela pasta do usuário, ficam fora da seleção.
2. **Toca processo de outra sessão?** Não. O único processo encerrado é o filho que o próprio teste cria (`tests/test_hooks.py:819-821`). Nos hooks `agentes` e `pesado`, a checagem de PID usa o sinal 0, que só pergunta se o processo existe (`hooks/agentes.py:485`, `hooks/pesado.py:314`).
3. **Alguma guarda dos hooks muda?** Não. `hooks/` e as fixtures estão fora do diff.
4. **Sai algo do `test_hooks`?** Não. `tests/test_hooks.py` não muda, e as quatro fatias seguem com todas as fixtures; as do módulo novo rodam uma vez a mais.
5. **A seleção é a prometida?** Sim. Entram só as fixtures do `pesado` e as que citam PID (`tests/test_hooks.py:860`): 18 do `agentes` e 26 do `pesado`, iguais aos mínimos que o módulo exige.
6. **A mudança em `bin/forge-testes` enfraquece a escolha de testes?** Não. É um nome a mais na lista, então o plano só pode crescer.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma regra, trava, exceção, limite ou asserção sai ou muda, e nenhum teste passa a ser pulado no CI. O diff só acrescenta teste.

## Provas
- `tests/test_hooks_lote_pid.py`: 1 teste, `OK`, em 42 s. Duas fixtures saíram puladas, porque o sandbox não deixa ler o namespace de PID do processo pai; no CI essa condição não pula (`tests/test_hooks.py:818`).
- Isolamento: rodei o módulo com uma pasta de estado vazia indicada por mim, e ela continuou vazia. Os hooks usaram as pastas temporárias do teste.
- `tests/test_testes_tocados.py`: 256 testes, `OK`, 1 pulado pelo sandbox.
- Suíte e mutação: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código que o módulo chama, e os dois testes acima. Não verificado: a alteração deliberada do hook `agentes` que o PR descreve em "Como medir"; não a repeti.
