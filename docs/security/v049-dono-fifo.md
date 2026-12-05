---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-dono-fifo
commit: abc64651f30e37e3a126e67375acd61e8437565d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 dono-fifo (PR 1224, E1.500, volta 1)

- ci: abc64651f30e37e3a126e67375acd61e8437565d verde
- detalhe: `gh run list` da branch: CI (47531890552), Catraca e Obsoletas com sucesso no abc64651; `tests.test_forge_dono` nesta cópia: 119 testes, OK; `DiretorioEmPedidos`: 3 testes, OK.

Escopo: só o delta `b3425323..abc64651` (a rodada anterior fica no git, commit e0ddcae2). `forge-check parecer delta` deu `revalida: sim`; no domínio, só `bin/forge_dono.py` (`_ler_com_teto`); fora dele, `tests/test_forge_dono.py` e a spec de mutantes, lidos só para fechar o A2. Depois do abc64651 só entraram pareceres (`bin/forge_dono.py` igual ao do abc64651).

Gatilhos: leitura de entrada não confiável em disco (docs/pedidos, KANBAN.md) que alimenta a caixa de decisões do dono; negação de serviço local.

## Veredito
Afrouxa: não. Aprovado. Os ataques do E1.490 seguem fechados no novo head:
- Nenhuma decisão aberta some calada: o diretório agora levanta `OSError` pelo `S_ISREG` (`bin/forge_dono.py:615`) e vira o aviso "ilegível" com rc 0 nos dois sítios (`DiretorioEmPedidos` herda os dois testes de `FifoEmPedidos`, `tests/test_forge_dono.py:894`).
- Janela entre checar e abrir: o tipo é conferido por `fstat` no fd já aberto (`:615`), sem nova abertura; `O_NONBLOCK` mantido (`:613`).
- Link não é seguido: `O_NOFOLLOW` mantido (`:613`); link para fora e link para FIFO dão `ELOOP`.
- Descritor não vaza: `try/except BaseException` fecha o fd em toda falha antes do `fdopen` (`:614-620`); depois do `fdopen`, o objeto é dono do fd e o `with` fecha (sem fechamento duplo no caminho normal). Sonda própria no head (ambiente mínimo, `-I`, 50 chamadas cada): diretório, FIFO, link, link para FIFO e regular, todos com fds antes=4 depois=4.

## Achados anteriores
- A1 (bloqueante, fd vaza no diretório): corrigido em `bin/forge_dono.py:614-620`, conforme a correção mínima proposta; a sonda S1 da rodada anterior virou teste (`test_diretorio_nao_vaza_descritor`, `tests/test_forge_dono.py:903`) e dá 4/4.
- A2 (recomendado, falta o teste do ataque 5 e o mutante do fechamento): corrigido; `DiretorioEmPedidos` cobre o diretório nos dois sítios e a contagem de `/proc/self/fd`; M4 na spec troca o `os.close(fd)` por `pass` contra esse teste; o M1 seguiu a nova linha do `S_ISREG`. Mutantes não rodados nesta máquina (brief).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff, sonda local na área de rascunho (prazo de 20 s), `tests.test_forge_dono`, `gh run list`. Varredura de segredo não se aplica (sem credencial no delta).
