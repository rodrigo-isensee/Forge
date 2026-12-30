---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: a8834277e5deea6c848bbdce70334a1ece29bf57
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, a parada da ferramenta de cópias (E900.1288, PR 2030)

Reprovado. O comportamento passou em todos os cenários. O que reprova é a prova do neto do hook: o teste passa sem o conserto e o mutante da guarda sobreviveu no CI.

O brief pedia o head `503e7170f62d2cee9c15870f2581bee48f479954`. Durante a revisão a branch avançou um commit, que só troca o teste apontado por uma spec de mutante (`tests/mutantes/v052-copia-criacao-desfaz.json`). O parecer vale para o head novo. As execuções locais foram no anterior, com o mesmo `bin/forge-copia` e os mesmos testes.

CI do head, lido antes de fechar: falha a spec `tests/mutantes/v052-copia-parada-2.json` (check-run 163580071453) e as partes da suíte ainda corriam. Por isso não há linha `ci:`. No head anterior a falha era a outra spec (check-run 163571950210, a espera do sinal durante o `worktree add` em `bin/forge-copia:605`); essa spec não falha no head novo.

afrouxamento real: não. Nenhuma recusa nem conferência fica mais fraca. O teste existente que mudou ficou mais estrito, e as specs editadas acompanham o texto novo das linhas.

## Achados
- A1 (bloqueante) tests/test_copia_parada.py:287 · o teste do neto do hook passa sem o conserto (base: 3 de 5) e o mutante de bin/forge-copia:611 sobreviveu no CI: o shell da frente sai logo e o SIGHUP do fim da sessão mata o neto. Manter o shell vivo após o `echo` (base: 0 de 5; head: 5 de 5).
- A2 (recomendado) tests/test_copia_parada.py:192 · instável sob carga: falhou 1 vez em 4 aqui (processo ainda vivo após a janela de 1 s, sumido em seguida, na limpeza do teste); passou nas 3 repetições.
- A3 (recomendado) bin/forge-copia:401 · limpar parado no meio da busca no remoto sai pelo sinal sem nenhuma mensagem (stdout e stderr vazios). Nada muda no disco. A criação parada diz o que houve.

## Passos do A1
1. `bin/forge-testes --vermelho a29105be75a0744108e4e84ac9febdd40a498777 --modulos test_copia_parada`: o teste sai `não prova (passa na base)`.
2. Rodar o mesmo teste 5 vezes contra o `bin/` da base: passa 3.
3. Trocar no roteiro `echo "saiu $?"` por `echo "saiu $?"; sleep 1.5` e repetir: base passa 0 de 5, head passa 5 de 5.

Esperado: o teste cair sem o conserto, sempre. Obtido: depende do tempo entre o desfazer e o fim da sessão do terminal. A correção do passo 3 não foi conferida contra o mutante. Severidade: média. Dono: `tech-lead`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: TERM e INT na busca no remoto, sem processo vivo | classe `Limpeza` e CT-01 | origin que nunca responde | passou (A3) |
| CA-2: TERM e INT no clone e na worktree, sem cópia pela metade | CT-02 | momento do sinal, com e sem terminal | passou |
| CA-3: parada no hook, inclusive com neto que ignora o pedido | CT-03 | sessão própria do hook | passou |
| CA-4: parada na instalação e na espera de dependências | CT-02 e `Espera` | instalação em curso | passou |
| CA-5: o neto do hook não recria o destino (A6 do PR 2010) | CT-04 | shell vivo à frente | fechado no comportamento; teste fraco (A1) |
| CA-6: criação que falha não apaga o que já existia | CT-05 | pasta vazia, com arquivo, de cima | passou |
| CA-7: uso comum igual | CT-06 | com e sem terminal | passou |

## Cenários e resultado real
Sondas em repositórios descartáveis, com origem local; o processo que sobra se procura por uma marca no ambiente.

- CT-01: limpar preso na busca, TERM e INT: saída pelo sinal, nenhum git vivo, cópia intacta.
- CT-02: TERM e INT em cada ponto (clone, checkout, instalação; `worktree add`, checkout, `read-tree`, instalação) e Ctrl-C num terminal: pasta de cópias vazia, sem processo, com a mensagem `parei no meio da criação: apaguei o que ela criou`.
- CT-03: hook com neto que ignora TERM, INT e HUP, sem terminal (três sinais) e com terminal (Ctrl-C, TERM, HUP): nada vivo, destino ausente. Hook global no clone, TERM: o mesmo.
- CT-04: ver os passos do A1.
- CT-05: base inexistente em pasta vazia que já existia: rc=1 e a pasta fica. Destino com arquivo: rc=2 e o arquivo fica. Parada em pasta vazia que já existia: ela fica, vazia.
- CT-06: criar (clone e worktree) rc=0; repetir no mesmo destino recusa com rc=2; `limpar --seco` e `limpar` de item acabado rc=0 e a cópia sai. Item não acabado fica.

Limites declarados no corpo do PR, sem achado novo: SIGKILL, e TERM ou HUP só na ferramenta com terminal fora do `post-checkout`. O A5 do PR 2010 (hook declarado na config) segue declarado como não coube.

## Testes e mutação
`python3 -B -m unittest tests.test_copia_parada`: 19 testes, 1 falha e 1 erro, os dois no teste do A2; repetido 3 vezes sozinho, `OK`.

Mutação: a do CI. A rodada local de um mutante não executou (semáforo acima do teto, 3 tentativas). `bin/forge-mutante --cobertura --base a29105be75a0744108e4e84ac9febdd40a498777` não lista condição sem mutante.

```
vermelho: base=a29105be75a0 head=503e7170f62d módulos=test_copia_parada (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-parada.md
tests.test_copia_parada.SobrasDaCriacao.test_com_terminal_o_neto_do_hook_nao_recria_o_destino · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (API ausente)=2; prova (asserção)=15; prova (exceção)=1
```
