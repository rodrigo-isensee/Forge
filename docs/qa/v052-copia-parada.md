---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: 601630877bf67cd228553c8a5eb5db01aabd0014
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, a parada da ferramenta de cópias (E900.1386, delta do PR 2030)

Aprovado. O conserto do teste instável não esconde defeito do código: o teste cai sem a guarda e passou nas 15 rodadas com ela, na máquina cheia. Seguem abertos os dois achados recomendados do parecer anterior (commit 0ea6455eb9e3), que o delta não toca.

- ci: 601630877bf67cd228553c8a5eb5db01aabd0014 verde

CI lido por `gh pr checks 2030`: as 10 partes da suíte, a instalação, as specs de mutação do diff (entre elas `tests/mutantes/v052-copia-parada.json`) e a catraca verdes; o único pendente é `bateria (suíte verde, falta parecer)`, que espera o parecer.

afrouxamento real: não. O delta não muda código: nenhuma recusa nem conferência da ferramenta fica mais fraca. No teste, a asserção do status do filho passou de "TERM ou KILL" para "diferente de 0"; continua exigindo que a ferramenta o tenha alcançado (`killpg` chamado), que ele tenha saído e que a ferramenta saia pelo TERM, e o teste segue caindo sem a guarda.

## Achados
- A3 (recomendado) bin/forge-copia:401 · limpar parado no meio da busca no remoto sai pelo sinal sem mensagem. Já vinha do parecer anterior e segue fora deste PR, nas ideias.
- A4 (recomendado) bin/forge-copia:735 · com terminal, TERM, HUP ou Ctrl-C na parada deixam vivo o neto do comando da versão até a sessão do terminal acabar. Trocar `encerravel()` por `encerravel(True)` resolve sem somar linha.

## O que mudou desde o parecer anterior
Passos, esperado e obtido do A4: parecer anterior, no commit 0ea6455eb9e3bb69f584a802dc6fdd2110b932a8. Severidade baixa; dono: `tech-lead`.

`forge-check parecer delta` lista `tests/test_copia_parada.py` e `tests/test_testes_tocados.py`.

| Item | Conferência | Resultado |
|---|---|---|
| Merge da develop (ae99d438c) | diff do PR antes (a29105be75a0..e7aebb99b93e) e depois (09edac6ee609..ae99d438c), sem as pastas de parecer | mesmas linhas `+` e `-`; difere só uma linha de contexto vinda da develop, em `tests/test_testes_tocados.py` |
| Teste instável (601630877) | a classe `NoProcesso` 15 vezes | 15 rodadas sem falha (carga de 17 a 33) |
| Causa da instabilidade | status do filho nas 4 combinações, 3 rodadas, em cópia descartável | sem a espera depois do número: sinal 15; com ela: sinal 13 |
| Guarda tirada (`bin/forge-copia:388`, a segunda chamada de `encerrar`) | o teste 2 vezes em cópia descartável | cai nas duas: 3 das 4 combinações na primeira, 4 na segunda |

Sobre o sinal 13 (SIGPIPE, causa lida no código): entre dizer o número e o exec, o filho ainda tem o tratador da ferramenta. O SIGTERM faz o `preexec_fn` falhar e o filho morre ao avisar o pai, que já fechou o canal. O comando não chega a rodar, e a asserção antiga (só TERM ou KILL) é que reprovava esse desfecho.

Sem a guarda, o caso `m.ler` sem a espera passou em uma das duas rodadas: depende da hora. Os dois casos de `m.com_teto` caíram nas duas, e o teste inteiro também.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: TERM e INT na busca no remoto, sem processo vivo | classe `Limpeza` | origin que nunca responde | passou no CI (A3) |
| CA-2: TERM e INT no clone e na worktree, sem cópia pela metade | `Espera`, `SobrasDaCriacao` e o teste mudado | momento do sinal, antes do número e antes do exec | passou |
| CA-3: parada no hook, inclusive com neto que ignora o pedido | classe `Limpeza` | sessão própria | passou no CI |
| CA-4: parada na instalação, na versão e na espera de dependências | `Espera` | comando em curso | passou no CI; A4 com terminal |
| CA-5: o neto do hook não recria o destino | `test_com_terminal_o_neto_do_hook_nao_recria_o_destino` | shell vivo à frente | passou no CI |
| CA-6: o desfazer não apaga o que não criou | `test_a_pasta_de_cima_que_outro_refez_fica` | pasta refeita, link | passou no CI |
| CA-7: uso comum igual | suíte do CI | com e sem terminal | passou no CI |

## Testes, vermelho e mutação
`python3 -B -m unittest tests.test_copia_parada.NoProcesso` no head: 6 testes, `OK`, 15 vezes. O resto do módulo e da suíte é o do CI.

Vermelho do teste mudado, com a guarda tirada: `Ran 1 test`, `FAILED (failures=1, errors=2)` e, na segunda rodada, `FAILED (failures=2, errors=2)`. Não se usa `forge-testes --vermelho`: o delta não muda código para reverter.

Mutação: a do CI. O `bin/forge-mutante` local, chamado duas vezes para a guarda acima, não executou nada (semáforo da máquina, CPU estrangulada); a prova local é a remoção à mão. O delta não muda linha de guarda.

Carga, pelo `cpu.stat` do cgroup: usage_usec 816346385064 às 21:52 e 818307732167 às 22:00; throttled_usec 1039330075269 no fim (a leitura do início não o trouxe).
