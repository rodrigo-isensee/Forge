---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada-sinal
commit: f8d873f9a473523b980dba7d4a571a0649df4674
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2027-01-02
---
# QA: v052, parada durante o comando com teto (E900.2027, PR 2124, volta 1)

- ci: f8d873f9a473523b980dba7d4a571a0649df4674 verde

## Veredito
Aprovado, sem bloqueante. Delta conferido: `1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3..f8d873f9a473523b980dba7d4a571a0649df4674` (`bin/forge-copia`, o teste, a spec de mutantes e o fragmento). Com o `SIGCHLD` ignorado por quem chama, o `com_teto` devolve o código do comando, dentro e fora do `parada`, e nas sondas nenhum sinal foi a número já solto.

Afrouxamento real: não. O delta só soma cinco linhas ao `com_teto`, dois testes, três mutantes e uma linha no fragmento; nenhuma regra, teste, mutante ou invariante sai nem muda. O comando passa a receber o `SIGCHLD` padrão onde herdava o ignorado, o que não afrouxa controle algum.

Bloqueantes da rodada anterior: este papel não tinha nenhum. O A3 desta rodada de QA (o mesmo ponto do bloqueante da segurança e do recomendado do review) está resolvido, provado pelas sondas S6 e S7.

## Achados
- A1 (recomendado) bin/forge-copia:1687 · `ler(..., teto)` ainda prende no mesmo instante, provado por injeção na rodada 1; anterior ao PR, fora do escopo dele e anotado para outro. O delta não toca nele. Média.
- A2 (recomendado) bin/forge-copia:427 · sinal tratado dentro de `Popen.__del__` é descartado: o comando segue, sai 0 e os sinais ficam bloqueados. Acontece na base; o delta não toca nele. Baixa.

## Sondas
- S6 · `SIGCHLD` ignorado herdado, saída 7 e SIGKILL, com e sem `parada` · espera: 7 e -9 · obtido: base 0 e 0; anterior `ChildProcessError` com SIGKILL a número solto; head 7 e -9, sem sinal
- S7 · idem, sinal no meio do comando · espera: nenhum sinal a número solto · obtido: base e anterior com `parada` mandam SIGKILL a número solto; head só a filho vivo ou não recolhido, e sai por -15, -1, -2, 143 e 129
- S8 · head, `SIGCHLD` padrão e com tratador próprio: saídas 0, 7, -9, teto, neto, exceção, três sinais · espera: como o anterior · obtido: iguais; o tratador segue o mesmo e é chamado
- S9 · head, teto 0.3 e 0, neto, exceção e programa ausente com `SIGCHLD` ignorado · espera: 124, a exceção e ignorado de volta · obtido: assim; ninguém vivo
- S10 · head, `SIGCHLD` ignorado, sinal injetado por instrução, três sinais · espera: encerra · obtido: 2191 instantes, nenhum preso
- S11 · o mesmo, olhando a reposição · espera: ignorado de volta · obtido: perde-se entre trocar o tratador e o `try`, e no `finally` antes de repor; só se vê com quem capture a exceção e siga

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Código do comando com `SIGCHLD` ignorado | `test_o_com_teto_com_o_sigchld_ignorado_por_quem_chama`; S6 | com e sem `parada` | passou |
| Nenhum sinal a número já solto | o mesmo teste; S6 e S7 | comando já terminado e parada no meio | passou |
| Tratamento reposto na saída | o mesmo teste; S9, S11 | retorno, teto, exceção, parada | passou, com o limite abaixo |
| Tratador próprio de quem chama não é tocado | `test_o_com_teto_nao_toca_no_sigchld_que_nao_e_ignorado`; S8 | padrão e tratador próprio | passou |
| Três sinais, teto, morte do grupo, códigos de saída | `test_copia_parada` no CI; S8 e S10 | teto 0, neto vivo | passou |
| Ninguém fica vivo | S6 a S9 (varredura dos processos marcados) | comando e neto | passou |

## Reposição do `SIGCHLD` (S11)
As janelas que o interpretador alcança ficam entre a chamada que põe o padrão e o `try`, e no `finally`, entre as reposições de SIGTERM e SIGHUP e a do `SIGCHLD`. Nas linhas do `try` interno e do `while`, a injeção só perdeu a reposição em `NOP` e `NOT_TAKEN`, instruções onde um sinal de verdade não é entregue. Não é achado: o único ponto de entrada da ferramenta roda sob o `parada`, que leva o processo a morrer pelo sinal, e o `finally` de SIGTERM e SIGHUP tem a mesma construção de antes.

## Limites
A S10 e a S11 rodaram só no head. O `ler` e o `filho` com `SIGCHLD` ignorado ficaram fora de propósito; o delta não muda o caminho deles. A S6 e a S7 chamam o `com_teto` direto, com o `SIGCHLD` ignorado antes do exec.

## Vermelho antes do verde
`bin/forge-testes --vermelho 1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3 --modulos test_copia_parada`, como root (só as linhas do veredito):

```
vermelho: base=1e30bfd8e96b head=f8d873f9a473 módulos=test_copia_parada (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-parada-sinal.md
mantidos no HEAD: tests/mutantes/v052-copia-parada-sinal.json, tests/test_copia_parada.py
tests.test_copia_parada.NoProcesso.test_o_com_teto_com_o_sigchld_ignorado_por_quem_chama · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=25; prova (asserção)=1
```

O `test_o_com_teto_nao_toca_no_sigchld_que_nao_e_ignorado` passa na base por ser teste de preservação; quem mostra que ele falha é o mutante PS9.

## Mutantes (registro do CI do PR, job 165067325172)
```
base=bfc26bda4011fd0be267f880bddc01cf1aea3422 mb=bfc26bda4011fd0be267f880bddc01cf1aea3422 rev=b40c833882bc80c9968b1164ad365fb5e7e1cd2f
forge-mutante: pedido=v052-copia-parada-sinal rev=b40c833882bc spec=7f2f2b2034b86da8e0e26fb91875d45562a91fe5360ae792e70004645b814dc5
PS1 · morreu · bin/forge-copia:2991
PS2 · morreu · bin/forge-copia:2992
PS3 · morreu · bin/forge-copia:2997
PS4 · morreu · bin/forge-copia:2998
PS5 · morreu · bin/forge-copia:3001
PS6 · morreu · bin/forge-copia:3003
PS7 · morreu · bin/forge-copia:2982
PS8 · morreu · bin/forge-copia:3008
PS9 · morreu · bin/forge-copia:2981
```
`bin/forge-mutante --cobertura --base 1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3`: rc 0; as três linhas de guarda novas (2981, 2982 e 3008) têm mutante declarado.

## Permissões e acessibilidade
Não se aplicam: ferramenta de linha de comando, sem tela nem papel de usuário.

## Rodada 1 (head 1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3, E900.2004)

Parecer da rodada: aprovado, escopo completo.

CI lido naquela rodada: 1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3 verde.

### Veredito
Aprovado, sem bloqueante. No head o `com_teto` não ficou preso em nenhum ensaio, nos três sinais; na base o processo preso foi reproduzido com a trava real do `Popen`.

Afrouxamento real: não. O diff muda só a espera do `com_teto`, soma dois testes, a spec de mutantes e o fragmento; nenhuma regra, teste ou invariante sai, e o mutante já declarado para o rc 124 do teto (em `tests/mutantes/`) segue aplicável ao mesmo trecho.

### Achados da rodada 1
- A1 (recomendado) bin/forge-copia:1687 · `ler(..., teto)` ainda prende no mesmo instante (`_wait:2063`), provado por injeção no head; `ramos_vivos` usa a mesma espera com prazo (só leitura do código). Anterior ao PR e fora do escopo dele. Média.
- A2 (recomendado) bin/forge-copia:427 · sinal tratado dentro de `Popen.__del__` é descartado: o comando segue, sai 0 e os sinais ficam bloqueados. Acontece na base e no head. Baixa.
- A3 (recomendado) bin/forge-copia:2988 · com `SIGCHLD` ignorado por quem chamou, o comando que termina faz o `com_teto` levantar `ChildProcessError`; a base devolvia rc 0, mesmo para saída 7. Baixa.

### Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Base fica presa com o sinal no instante | sonda S1; vermelho do teste novo | entre tomar a trava e o `try` | reproduzido |
| Head encerra em SIGTERM, SIGHUP e SIGINT | sonda S2; `test_o_sinal_com_a_trava_do_popen_tomada_ainda_encerra` | toda instrução dentro do `com_teto` | passou, com a ressalva do A2 |
| Mesmo código de saída (pelo mesmo sinal) | sondas S2 e S5 | com e sem `parada` | passou |
| Teto sai 124 | sonda S3; `test_o_com_teto_diz_o_rc_e_mata_no_teto_e_na_excecao` | teto 0 e neto vivo | passou |
| Código do comando | sonda S3; o mesmo teste | saída 0, 7 e morte por sinal | passou, com a ressalva do A3 |
| Ninguém fica vivo | sondas S2 e S3 (grupo do comando) | teto e parada | passou |

### Sondas da rodada 1
- S1 · base, sinal em cada instrução, trava real, `exit 7` · espera: preso no instante · obtido: preso com os três sinais (13, 12 e 13 ensaios), em `_wait` 2063 a 2073; pilha `__exit__` → `wait`; também com teto vencendo e comando longo (SIGTERM)
- S2 · head, mesma injeção, 12719 ensaios, três sinais, comando curto, teto e longo · espera: sai pelo sinal, ninguém vivo · obtido: nenhum preso nem órfão; 97 saíram 0, todos em `__del__` ou `_internal_poll` (A2); os demais saíram pelo sinal
- S3 · head e base: saída 0, 7, SIGKILL, teto 0.3 e 0, neto, programa ausente · espera: iguais à base · obtido: 0, 7, -9, 124, 124, 124 e `FileNotFoundError` nos dois; no head ninguém vivo
- S4 · `SIGCHLD` ignorado, comando que termina · espera: o rc, como na base · obtido: base 0 (também para saída 7), head `ChildProcessError` (A3); no teto os dois dão 124
- S5 · sinal de outro processo durante o comando, com e sem `parada` · espera: iguais à base · obtido: -15, -1, -2 com `parada`; 143, 129 e `KeyboardInterrupt` sem ela, nos dois

### Limites das sondas
A injeção por instrução cobre mais pontos do que o interpretador usa para entregar um sinal de verdade. Na base, `teto` e `longo` pararam nos primeiros ensaios presos e não foram medidos com todos os sinais.

### Vermelho antes do verde
`bin/forge-testes --vermelho 79c8c25bef0a7b18b4617dded14855b3558da82c --modulos test_copia_parada`, como root:

```
vermelho: base=79c8c25bef0a head=1e30bfd8e96b módulos=test_copia_parada (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-parada-sinal.md
mantidos no HEAD: tests/mutantes/v052-copia-parada-sinal.json, tests/test_copia_parada.py
tests.test_copia_parada.NoProcesso.test_o_sinal_com_a_trava_do_popen_tomada_ainda_encerra · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=23; prova (asserção)=1
```

O `test_o_com_teto_diz_o_rc_e_mata_no_teto_e_na_excecao` passa na base por ser teste de preservação; quem mostra que ele falha são os mutantes do teto, da morte do grupo, da exceção que sobe e do rc 124.

### Mutantes (registro do CI do PR, job 165046237760)
Spec `tests/mutantes/v052-copia-parada-sinal.json`, seis mutantes, todos mortos. As linhas abaixo são as do registro, sem o ID de cada mutante:

```
base=79c8c25bef0a7b18b4617dded14855b3558da82c mb=79c8c25bef0a7b18b4617dded14855b3558da82c rev=122454d92473165df4feda714a46b81e1fb5f9de
forge-mutante: pedido=v052-copia-parada-sinal rev=122454d92473 spec=3c6220119e0b81869cd8df281a942f7b029dedb5b0640f3431d0ec77f864b7e9
morreu · bin/forge-copia:2988  (a espera não toma a trava do Popen)
morreu · bin/forge-copia:2989  (o teto vence)
morreu · bin/forge-copia:2994  (a exceção e o teto matam o grupo)
morreu · bin/forge-copia:2995  (a exceção que não é o teto sobe)
morreu · bin/forge-copia:2998  (a parada espera o filho ser recolhido)
morreu · bin/forge-copia:3000  (o teto sai 124)
```
`bin/forge-mutante --cobertura --base 79c8c25bef0a7b18b4617dded14855b3558da82c`: rc 0; cada linha de guarda nova tem mutante declarado.
