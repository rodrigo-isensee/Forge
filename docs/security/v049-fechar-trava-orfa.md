---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: fda317a3bcbe33a31da960049cb1f0205613533a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, trava órfã no forge-fechar (E1.780), PR 1289, volta 2

**Afrouxa: não.** Gatilhos: controle do Forge (`bin/forge-fechar`, guarda de merge), arquivo de estado da trava em `~/.forge-contrib/run`.

Etapa E1.804. As voltas anteriores estão no git (a última, aprovada, em 3da146c7). Delta lido (`forge-check parecer delta`): `5187e992..fda317a3`. No domínio só `bin/forge-fechar:582`, onde o `wait "$dorme_pid"` do `fim` virou `while kill -0 "$dorme_pid"; do sleep 0.1; done`. `tests/mutantes/...json` fica fora do domínio. CI do head fda317a3 (run 47836899672): catraca, instalação, as 10 partes da suíte e a bateria verdes. Só a `bateria (espera parecer)` aguarda este parecer. `tests.test_fechar_trava_pr` rodado aqui: 19 testes, OK.

## Achados anteriores
- A1 (bloqueante): continua fechado no head. Com o filho vivo, o laço não termina, e o `rm -f "$trava"` vem depois dele. TERM, INT e HUP seguem ignorados no `fim`. Prova: S4 e o teste de abuso do item.

## Conferido no delta
- Zumbi: o filho morto e ainda não colhido responderia ao `kill -0`. O bash o colhe no próprio `sleep 0.1` em primeiro plano, que chama waitpid sobre todos os filhos. Na S4 o laço saiu 61 ms depois de o filho sair.
- Pid reaproveitado: o laço só passa a esperar um processo estranho se o pid for reusado entre a colheita e o próximo `kill -0`, uma janela de até 0,1 s. Para isso o contador teria de dar a volta inteira (`pid_max` 4194304 nesta estação). Um processo de outro usuário devolve EPERM e encerra o laço. Só um processo do mesmo usuário prenderia a trava, e o efeito é o lado seguro (a rodada nova para em 4). Ele não solta a trava com um filho vivo. Não há ganho para um atacante. Não é achado.
- A espera sem teto com o filho preso no `gh` é a mesma da volta 1: a trava fica, a rodada nova para em 4, e o KILL a libera pelo pid morto.

## Sondas
- S4 · `s4.sh` (o `fim` do head com o filho `bash -c 'trap "" TERM; sleep 2'`), TERM ao pai em 0,5 s · espera: o fim só depois da saída do filho, e logo depois · obtido: filho sai 1796652837.749, fim 1796652837.810, rc=143

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta, o arquivo de testes do item e a sonda S4, todas locais e passivas.
