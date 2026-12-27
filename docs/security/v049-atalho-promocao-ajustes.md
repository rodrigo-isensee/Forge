---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promocao-ajustes
commit: 77d5a30e9e2e644f16d5464091ea13a873174b53
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049-atalho-promocao-ajustes (E1.4012, PR 1823, corte K4)

- ci: 77d5a30e9e2e644f16d5464091ea13a873174b53 verde

Aprovado, sem achado. Li o diff de `6e37dfceb` a `77d5a30e9` e o caminho do `deps --selar` em `bin/forge-copia`, que este PR não muda.

**Afrouxamento real: não.** O teto da promoção no laço diminui e nenhuma conferência muda.

## Gatilhos
Gatilhos: comando fora do sandbox sobre pasta que o agente escreve, dependência de terceiros reaproveitada entre cópias.

## O A1 do PR 1820 está fechado
- **Código:** o laço chama a promoção com 60 s (`scripts/jarvis:239`). O teste `test_toda_promocao_tem_teto` cobra o valor, e o mutante que volta o teto a 300 s está em `tests/mutantes/v049-atalho-promove-dependencias-2.json`, com o job de mutação do CI verde.
- **Sonda no laço, com a `forge-copia` real:** repeti o ataque do A1, uma espera com um arquivo esparso de 8 TiB. O registro disse `teto=60 segundos=60 rc=124`. A trava apareceu presa nas 99 leituras feitas durante as duas passadas, a do laço e a do fechar (teto de 3 s na sonda).
- **O que sobra, já descrito no A1:** a espera hostil continua no lugar e prende a trava de novo a cada passada, agora até 60 s a cada 660 s no intervalo padrão. No fechar, a promoção ainda pode usar o que resta de `FORGE_LIMPEZA_TETO` (até 300 s), uma vez por sessão. O limite de tamanho por espera, em `bin/forge-copia`, segue para cartão, como o A1 já dizia.

## O registro novo
| Pergunta | Resultado | Evidência |
|---|---|---|
| Segue link? | Não: o registro que é link é recusado antes da leitura e da escrita, e nada roda | `scripts/jarvis:222`; teste `test_registro_que_e_link_nao_e_seguido`; sonda com link quebrado: o alvo não foi criado |
| Cresce? | Não acumula: cada passada regrava o arquivo com até 19 linhas antigas, a saída da vez e a linha nova | `scripts/jarvis:226-229`; sonda de 26 passadas com 200 esperas inválidas: parou em 99.440 bytes, com 20 linhas de passada |
| O agente forja uma linha `passada`? | Não: o nome da espera sai escapado, sem quebra de linha | `bin/forge-copia:1092`; sonda com quebra de linha no nome: 0 linhas falsas |
| Quem lê? | Só o dono (`0600`) | `scripts/jarvis:227`; sonda |

Dois limites, sem caminho de ataque:
- **Troca por link entre a conferência e a escrita, ou pasta de estado que é link:** o atalho não as detecta. Só quem já escreve na pasta de estado, fora do sandbox, faria isso. A chamada vizinha (`scripts/jarvis:207`) tem o mesmo limite.
- **Tamanho da saída de uma passada:** não tem teto próprio. Depende do número de esperas, para no corte do teto e é trocada na passada seguinte.

## Execução
- `tests.test_jarvis_promove_dependencias` no head: 16 testes, OK.
- Três sondas em pasta temporária, com HOME e estado próprios.
- CI do head: suíte (10 partes), instalação, catraca e as duas specs de mutação verdes; só `bateria (espera parecer)` pendente.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale o da D2 (conteúdo da espera), descrito no parecer do PR 1820. Não verificado: se 60 s bastam para promover uma espera legítima grande com a máquina carregada; o corte só adia a promoção e fica no registro. Não rodei varredura de segredo nem de dependência, porque o diff não toca segredo, dependência nem workflow.
