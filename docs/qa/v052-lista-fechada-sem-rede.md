---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-lista-fechada-sem-rede
commit: d2350b975199a1312290c6982973e8fbddd3d847
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, leitura da lista fechada sem resposta do servidor (PR 2005, E900.1108)

Base `1e35fd51d9096a63cf286065063f620a17d57b18`, head `d2350b975199a1312290c6982973e8fbddd3d847`.

A recusa pedida funciona. Reprovado pela mensagem: há configuração comum de usuário em que o comando que ela manda rodar responde, a conferência segue recusando e nada diz como sair (A1).

- ci: d2350b975199a1312290c6982973e8fbddd3d847 verde

Fora os checks que esperam o parecer ou o rótulo. As duas specs de mutantes do diff passaram no CI (checks `mutação (specs do diff)`); mutação local não rodada.

afrouxamento real: não. A única mudança de decisão é uma recusa nova antes da leitura do ref local; o resto do caminho é o mesmo. Os testes que trocaram de valor passaram a exigir recusa onde antes aceitavam `{7}` ou dormência, e o caso que saiu (sem `origin` e sem ref local) está no módulo novo.

## Achados

- A1 (bloqueante) bin/forge_pareceres.py:601 · origin que só resolve pela config global (insteadOf, core.sshCommand) ou por GIT_SSH_COMMAND: git ls-remote dá rc=0 e o pr --previo dá rc=1 (base: rc=0). O comando da mensagem não acusa nada e ela não diz como sair
- A2 (recomendado) bin/forge_pareceres.py:601 · chave ssh que o sandbox esconde: a mensagem cita credencial, mas não diz que a sessão do agente não tem a chave nem o que fazer nesse caso, e o erro do git não aparece nela

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: com `origin` que não responde, recusa | sondas CT-03 a CT-06 e `test_origin_que_nao_responde_recusa_e_diz_o_que_fazer` | caminho inexistente, https e ssh fora, ssh sem resposta | passou |
| CA-2: `origin` que responde e sem `origin` não mudam | sondas CT-01 e CT-02, `test_com_resposta_nada_muda`, `test_sem_origin_vale_o_ref_local`, `test_sem_origin_e_sem_ref_local_dormente`, `test_outro_remoto_nao_e_o_origin` | sem `origin`, outro remoto, sem ref local | passou |
| CA-3: config ilegível ou `origin` sem endereço recusa | `test_config_que_nao_se_le_recusa`, `test_origin_sem_endereco_recusa` | config quebrada | passou |
| CA-4: a mensagem diz o que fazer e o comando dela resolve | sondas CT-07 a CT-09 | config global e ambiente do usuário | falhou (A1) |

## Cenários e resultado real

### Sondas lado a lado
Projeto descartável sem `.github/pareceres-lista-fechada.json`, com review e QA aprovados, `gh` e `ssh` falsos, sem rede externa. Comando: `forge-check pr p1 --base develop --previo`, com o `bin/` da base e o do head.

| CT | Situação | `git ls-remote origin refs/heads/develop` no terminal | base | head |
|---|---|---|---|---|
| 01 | `origin` local que responde | rc=0 | rc=0 | rc=0 |
| 02 | sem `origin` | não rodado | rc=0 | rc=0 |
| 03 | caminho que não existe | rc=128 | rc=0 | rc=1 |
| 04 | https fora do ar | rc=128 | rc=0 | rc=1 |
| 05 | ssh sem a chave | rc=128, `Permission denied (publickey).` | rc=0 | rc=1 |
| 06 | ssh sem resposta | não rodado | rc=0, 31,8 s | rc=1, 31,5 s |
| 07 | `url.<base>.insteadOf` global | rc=0 | rc=0 | rc=1 |
| 08 | `core.sshCommand` global, `origin` ssh | rc=0 | rc=0 | rc=1 |
| 09 | `GIT_SSH_COMMAND` no ambiente, `origin` ssh | rc=0 | rc=0 | rc=1 |

Sem `--previo` as mesmas situações foram rodadas: nessas sondas o `pr` sai com 1 na base e no head por não haver PR aberto, e a linha da recusa aparece só no head, em CT-03 a CT-09.

Saída real do head em CT-07, CT-08 e CT-09 (a mesma nas três):

    docs/reviews: review: leitura do status parecer-review recusada: o origin não respondeu ao git ls-remote ou a config dele não se lê; a lista fechada não se lê (M10.2). Rode git ls-remote origin refs/heads/develop nesta cópia, corrija o que ele acusar (rede, credencial, endereço; só https, ssh e arquivo valem) e repita o comando (R-REVIEW)

### Passos de A1
1. Num projeto com os pareceres aprovados, numa branch de trabalho: `git config --global core.sshCommand <comando ssh do usuário>` com `origin` em `ssh://`. Variantes: exportar `GIT_SSH_COMMAND`, ou `git config --global url.<base>/.insteadOf atalho:` com `origin` em `atalho:<repo>`.
2. `git ls-remote origin refs/heads/develop`: rc=0, devolve o commit.
3. `forge-check pr p1 --base develop --previo`: rc=1 com a saída acima; na base, rc=0.

Esperado: passar, ou a mensagem dizer que esta leitura não usa a config global nem as variáveis `GIT_*` e o que ajustar. Obtido: recusa que repetir o comando não resolve. O corpo do PR dá este caso (ssh que responde no terminal) como critério de reversão. Responsável sugerido: o autor do PR.

Contorno, lido no código e não provado aqui: gravar no `origin` o endereço real e a chave ou o host em `~/.ssh/config`, que o `ssh` padrão lê.

### A mensagem basta para sair do problema?
- Servidor fora do ar, caminho errado e https fora (CT-03, CT-04): sim. O comando acusa a causa; voltando o endereço a responder, é o caso CT-01.
- Sem servidor (CT-02): não há recusa.
- Chave escondida pelo sandbox (CT-05): em parte. O comando mostra `Permission denied`, sem apontar o sandbox (A2).
- Config global ou ambiente do usuário (CT-07 a CT-09): não (A1).

### Testes
`python3 -m unittest tests/test_lista_fechada_sem_rede.py` no head: `Ran 7 tests in 4.118s`, `OK`.

`bin/forge-testes --vermelho 1e35fd51d9096a63cf286065063f620a17d57b18 --modulos test_lista_fechada_sem_rede`:

    vermelho: base=1e35fd51d909 head=d2350b975199 módulos=test_lista_fechada_sem_rede (restrito por --modulos)
    revertidos à base: bin/forge_pareceres.py, changelog.d/v052-lista-fechada-sem-rede.md
    test_com_resposta_nada_muda · H=ok · B=ok · não prova (passa na base)
    test_config_que_nao_se_le_recusa · H=ok · B=falha · prova (asserção)
    test_origin_que_nao_responde_recusa_e_diz_o_que_fazer · H=ok · B=falha · prova (asserção)
    test_origin_sem_endereco_recusa · H=ok · B=falha · prova (asserção)
    test_outro_remoto_nao_e_o_origin · H=ok · B=ok · não prova (passa na base)
    test_sem_origin_e_sem_ref_local_dormente · H=ok · B=ok · não prova (passa na base)
    test_sem_origin_vale_o_ref_local · H=ok · B=ok · não prova (passa na base)
    contagem: não prova (passa na base)=4; prova (asserção)=3

(nomes encurtados: todos em `tests.test_lista_fechada_sem_rede.ListaFechadaSemRede`)

`bin/forge-mutante --cobertura --base <base>`: a única linha de guarda mudada, `bin/forge_pareceres.py:600`, está coberta por quatro mutantes declarados, incluindo um por operando do `and`.

Não verificado: a suíte inteira e a mutação (são as do CI); `parecer agregar` e `forge-fechar` sem resposta do servidor (lidos no código). Acessibilidade: não se aplica.
