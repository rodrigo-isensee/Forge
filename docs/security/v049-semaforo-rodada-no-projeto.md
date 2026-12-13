---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-rodada-no-projeto
commit: a66d6029bd391b2508ebb6599c41d7c96ee7eeba
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (PR 1381, E1.1305)

Escopo: o diff `e8136320..a66d6029` (`hooks/pesado.py`, `tests/test_semaforo_rodada.py`, o JSON de mutantes e o fragmento do changelog), lido inteiro. A mudança de controle é `hooks/pesado.py:476`: com `RODADA`, o comando sintético da rodada deixa de passar pelo filtro dos `pesados` e pega a vez também num projeto.

## Gatilhos
Gatilhos: hook de controle (semáforo `pesado`, PreToolUse/PostToolUse do Bash).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Por que a mudança não abre caminho:

- `RODADA` vem só do argv do processo (`hooks/pesado.py:569`, igualdade exata com `["--rodada"]`), nunca da entrada do hook nem da config do projeto. As quatro inscrições do `pesado.py` em `hooks/hooks.json` (PreToolUse e PostToolUse) passam só `-s -E <hook>`, sem `--rodada`; quem o passa são `bin/forge-testes:1438` e `bin/forge-mutante:1598`. Com `RODADA`, a entrada vira o evento sintético (`hooks/pesado.py:572-576`), e o stdin real é descartado.
- A chamada comum segue com `pesado(comando, pesados_da_raiz(...))` como antes; o atalho de `hooks/pesado.py:482` (não esperar por si mesma) continua só com `RODADA` e dono ancestral vivo.
- A raiz continua exigida (`hooks/pesado.py:474-476`): fora de projeto ou do clone, a rodada sai sem gravar nada.
- No sandbox do Bash, a pasta da máquina não grava e a rodada sai com rc 3 sem pedir a vez (ADR 0009), como antes.

Ataques testados (hook real do head, projeto descartável com um comando de teste genérico em `pesados` (`<teste-pesado>`), `FORGE_PESADO_ESPERA_S=2`; script em sonda local, não versionado):

1. Chamada comum se passando por rodada: PreToolUse com `ls --rodada`, `python3 hooks/pesado.py --rodada` e `.githooks/pre-push --suite` (o próprio comando sintético) no projeto. Espera: nenhuma vez. Obtido: rc 0, `.forge/run/pesado.json` ausente e a máquina sem marca nos três.
2. Pular ou tomar a vez de outra sessão viva (trava de um processo irmão vivo, não ancestral): `pesado.py --rodada` e PreToolUse comum do comando pesado declarado (`<teste-pesado>`). Espera: esperar o prazo e não tomar a vez. Obtido: os dois esperaram cerca de 2 s e o dono da trava ficou o mesmo (pid e `tool_use_id`).
3. Forçar a rodada em pasta qualquer ou com argv alterado: `--rodada` com cwd fora de projeto e `--rodada x` com um evento de `ls`. Espera: nada gravado. Obtido: rc 0, nenhum `pesado.json` criado em lugar algum e nenhuma vez no projeto.

Testes do PR que travam o comportamento: `tests/test_semaforo_rodada.py:233` (a rodada pega a vez no projeto) e `tests/test_semaforo_rodada.py:240` (o PreToolUse comum não a pega). Suíte: CI do PR 1381 no head a66d6029, todos os checks verdes, a instalação incluída, menos `bateria (espera parecer)`, que espera este parecer.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura do diff e sondas locais com o hook real; sem varredura de segredos nem de dependências, porque o diff não traz dependência nem credencial.
