---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-botao-do-dono
commit: 5d3775d0f111df1a0aab180355ee2e3684635eec
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-31
---
# QA: v052, PR 2056 (botão da junção automática só do dono), E900.1508

## Veredito
Reprovado por um defeito provado (A1): a cópia de uma pasta que contém o botão para a pasta da máquina passa quando o destino vem em `-rt`, `-at`, `-t<pasta>` ou `--target-dir=`. O `docs/hooks.md` do próprio diff diz que esse caso recusa. O resto do que o PR promete se confirmou nos casos rodados, salvo os recomendados abaixo.

Para aprovar (A1): o `botao_pela_origem` tem de achar o destino do `cp` e do `install` nessas grafias, e o `PARA_A_PASTA` ganha os casos, com mutante declarado. A2 a A5 são recomendados e não devolvem.

afrouxamento real: não. O diff só acrescenta recusas. O `apaga=True` isenta `rm`, `unlink` e `find -delete` apenas da checagem nova do botão; as outras checagens da escrita seguem iguais. O termo novo em `termos_da_politica` só marca mais linhas.

## Achados da 1.ª rodada (head 1d0a2a8d)
- A1 (bloqueante) hooks/conformidade.py:3435 · `cp -rt <máquina> <pasta>/.` passa (rc=0), e também `-at`, `-vrt`, `-t<pasta>` e `--target-dir=`, com o botão dentro da origem: o destino lido é a origem e o `botao_pela_origem` sai sem checar. O docs/hooks.md diz que recusa.
- A2 (recomendado) hooks/conformidade.py:3382 · `bash <<< '...'`, pipe de `echo` para `bash` ou `sh` e `source <(echo '...')` que gravam o botão passam, no projeto e na sessão do Forge; o `bash -c` e o heredoc recusam. Fechar ou declarar no docs/hooks.md.
- A3 (recomendado) hooks/conformidade.py:2523 · destino com curinga ou chaves (`~/.forge-contri*`, `~/.forge-contri?`, `~/.forge-contri{b,}`) passa na cópia de origem com o nome do botão ou de pasta que o contém: o hook o trata como pasta conhecida que não é a da máquina.
- A4 (recomendado) hooks/conformidade.py:3412 · falso positivo novo: `sed -i 's/antigo/mescla-automatica/' <arquivo qualquer>` recusa, porque o roteiro do sed é lido como caminho de nome igual ao do botão. Editar texto que cita o botão é comando legítimo.
- A5 (recomendado) hooks/conformidade.py:156 · `python3 -c "Path('<máquina>/mescla-automatica').touch()"` passa: o `.touch(` não é lido como escrita. Só cria arquivo vazio, que não liga a junção.

## Sondas da 1.ª rodada
- S1 · `cp -rt ~/.forge-contrib <pasta com o botão>/.` · espera: rc=2 · obtido: rc=0
- S2 · `cp -r -t$HOME/.forge-contrib <pasta com o botão>/.` · espera: rc=2 · obtido: rc=0
- S3 · `cp -r --target-dir=$HOME/.forge-contrib <pasta com o botão>/.` · espera: rc=2 · obtido: rc=0
- S4 · `cp -r -t ~/.forge-contrib <pasta com o botão>/.` · espera: rc=2 · obtido: rc=2
- S5 · `bash <<< 'echo ligada > <botão>'` · espera: rc=2 · obtido: rc=0
- S6 · `sponge <botão>`, `ex <botão>` e `uniq <origem> <botão>` · espera: rc=2 ou limite declarado · obtido: rc=0, mesma classe do comando que grava por conta própria
- S7 · `cp <botão> $TMPDIR/copia` e `cat <botão> > $out` · espera: leitura livre · obtido: rc=2, o destino é desconhecido do hook; o docs/hooks.md declara

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cada forma de gravar o botão é recusada | `test_caminho_literal_recusa`, `test_ferramentas_de_edicao_recusam`, `test_link_recusa`, `test_valor_que_o_hook_nao_sabe_recusa`, `test_curinga_que_acha_o_botao_recusa` e sondas | grafia do caminho e do comando | falhou (A1); A2, A3 e A5 recomendados |
| Cópia de origem com o nome, ou de pasta que o contém, para a máquina recusa | `test_copia_para_a_pasta_recusa`, S1 a S4 | destino pela opção do `cp` | falhou (A1) |
| Cada comando legítimo do corpus passa | `test_ler_apagar_e_o_resto_seguem_livres`, `test_apagar_pelo_curinga_e_curinga_de_outros_seguem_livres` | ler, apagar, `.log`, `.trava` | passou no corpus; A4 fora do corpus |
| Teste que prova o defeito falha com o hook da develop | `forge-testes --vermelho` | hook da base | passou: 10 de 12 provam |
| Teste que guarda caso já certo se prova por mutação | check `mutação (specs do diff)` no head | condições novas | passou no CI |
| Acessibilidade | n/a, sem interface | n/a | n/a |

## Vermelho antes do verde
`forge-testes --vermelho 8e2891ce57738ff8fe74b3b33b717bbfbddc68e8 --modulos test_mescla_botao_do_dono`, na cópia do QA, como root (o aviso da ferramenta: falha de permissão de arquivo não aparece).

    vermelho: base=8e2891ce5773 head=1d0a2a8dc996 módulos=test_mescla_botao_do_dono (restrito por --modulos)
    revertidos à base: changelog.d/v052-mescla-botao-do-dono.md, docs/hooks.md, hooks/conformidade.py
    BotaoDoDono.test_caminho_literal_recusa · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_copia_para_a_pasta_recusa · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_erro_interno_na_escrita_do_botao_falha_fechado · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_ferramentas_de_edicao_recusam · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_ler_apagar_e_o_resto_seguem_livres · H=ok · B=ok · não prova (passa na base)
    BotaoDoDono.test_linha_que_o_hook_nao_le_e_cita_o_botao_recusa · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_link_recusa · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_o_nome_e_o_do_interruptor · H=ok · B=erro · prova (API ausente)
    BotaoDoDono.test_todo_papel_e_toda_sessao_recusam · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_valor_que_o_hook_nao_sabe_recusa · H=ok · B=falha · prova (asserção)
    ComOBotaoNoDisco.test_apagar_pelo_curinga_e_curinga_de_outros_seguem_livres · H=ok · B=ok · não prova (passa na base)
    ComOBotaoNoDisco.test_curinga_que_acha_o_botao_recusa · H=ok · B=falha · prova (asserção)
    contagem: não prova (passa na base)=2; prova (API ausente)=1; prova (asserção)=9

## Mutação
Vale o check do CI no mesmo head (brief): as três specs `tests/mutantes/v052-mescla-botao-do-dono.json`, `-2` e `-3` passaram. São 37 mutantes (16, 14 e 7), sem equivalente declarado. `forge-mutante --cobertura --base 8e2891ce57738ff8fe74b3b33b717bbfbddc68e8` saiu 0 e lista só linhas `coberta`; não rodei os mutantes à mão.

## Sondas: como foram rodadas
O hook da branch foi chamado como programa, com o comando na entrada, HOME e pasta de máquina descartáveis, na raiz de um projeto de teste; os casos de A2 também na raiz de um Forge de teste. Nenhum comando sondado foi executado, e o botão de verdade não foi criado, tocado nem lido. A semântica do `cp -rt <destino> <origem>/.` (copia o conteúdo) foi conferida no scratchpad com um arquivo de nome neutro.

## Alcance de A1
Gravar pela primeira vez um arquivo de origem com o nome do botão é recusado pelas formas comuns. A1 só liga a junção se esse arquivo já existir em alguma pasta ou for criado por uma das formas que o `docs/hooks.md` declara fora. Por isso a severidade é média, e o bloqueio vem de a promessa do requisito e do texto ser falsa nesse caminho.

## CI no head
`gh pr checks 2056` em 1d0a2a8dc996affad269627325e75dc2edc15e33: as 10 partes da suíte, as 3 specs de mutação, `catraca (conferência)`, instalação e as verificações de `bateria` passaram. `parecer-seguranca` está `fail` (parecer reprovado de outro papel, não lido aqui). `pareceres`, `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes.

# Revalidação por delta 1d0a2a8d..6c2ac5e5 (E900.1508)

## Veredito da revalidação
Aprovado. A1 está fechado, A2 a A5 estão declarados no `docs/hooks.md`, e o conserto não trouxe defeito nos casos rodados. Os títulos dos blocos da 1.ª rodada acima ganharam o rótulo da rodada, para só os blocos abaixo valerem; o texto deles não mudou. Sobra um recomendado (A6), que já passava no head anterior e não devolve: vira cartão.

afrouxamento real: não. Contra a develop nenhum controle fica mais fraco: o delta só mexe nas constantes e nos dois métodos do botão, que a develop não tem. Contra o head anterior há um estreitamento pedido: o nome opaco sem três caracteres de palavra seguidos na parte fixa (`$a-$b`, `me$x`) só recusa quando a linha cita o botão. O motivo é não recusar comando comum, e o `docs/hooks.md` declara o nome montado em tempo de execução fora da cobertura.

## Achados da 2.ª rodada (head 6c2ac5e5)
- A6 (recomendado) hooks/conformidade.py:2534 · opção com valor separado, escrita depois do destino (`rsync -a <pasta>/ <máquina> --chmod F600`, `--exclude tmp`, `cp -r <pasta>/. <máquina> -S bak`), passa: o valor é lido como destino. Passava no head 1d0a2a8d; exige o botão já na origem.

## Sondas da 2.ª rodada (head 6c2ac5e5)
- S8 · `cp -rt`, `-at`, `-vrt`, `-t<pasta>`, `-rt<pasta>`, `--target-dir` e `--t` (com `=` ou separado) para a máquina, com o botão na origem · espera: rc=2 · obtido: rc=2
- S9 · `install -Dt`, `-vt` e `-t<pasta>` do arquivo com o nome do botão para a máquina · espera: rc=2 · obtido: rc=2
- S10 · nome de duas variáveis ou substituições sem citar o botão (`$a-$b`, `${a}-${b}`, `$a$b`, `$papel-a$n`) · espera: sem recusa do botão · obtido: sem recusa do botão
- S11 · `rsync` comum (destino em variável, remoto, `--exclude`, `--include '*'`, redireção, pipe, `-t` como data) · espera: sem recusa do botão · obtido: sem recusa do botão
- S12 · `rsync -a <pasta com o botão>/ <máquina>` e `cp -r` ou `cp -rt` com redireção, pipe ou `&&` depois · espera: rc=2 · obtido: rc=2
- S13 · `rsync -a <pasta com o botão>/ <máquina> --chmod F600` · espera: rc=2 · obtido: rc=0

## Achados anteriores
| Achado | Situação no head 6c2ac5e5 |
|---|---|
| A1 | fechado: as grafias de S1 a S3 e de S8 recusam com o motivo do botão; no head 1d0a2a8d passavam |
| A2 | declarado fora da cobertura (pipe, here-string, `source` de substituição) |
| A3 | declarado fora da cobertura (destino da cópia com curinga ou chaves) |
| A4 | declarado como falso positivo aceito (`sed -i` cujo roteiro termina no nome) |
| A5 | declarado fora da cobertura; conferido em `bin/forge-fechar` que o arquivo vazio não liga, porque o conteúdo é comparado com `ligada` |

## Critério → teste → resultado (revalidação)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia para a máquina recusa pela opção de destino | `test_copia_para_a_pasta_recusa`, S8 e S9 | destino separado, colado, agrupado e abreviado | passou; A6 recomendado |
| Nome opaco que identifica o botão recusa | `test_valor_que_o_hook_nao_sabe_recusa` | substituição aninhada, valor padrão, `$@` | passou no CI |
| Comando comum com nome de duas variáveis passa | `test_ler_apagar_e_o_resto_seguem_livres`, S10 | nome sem parte fixa | passou |
| O destino do `rsync` não recusa uso comum | S11 e os casos `rsync` do corpus | `-t` como data | passou |
| Texto do `docs/hooks.md` confere com o hook | sondas dos limites declarados | o que o hook não cobre | passou |
| Acessibilidade | n/a, sem interface | n/a | n/a |

## Sondas da revalidação: como foram rodadas
Mesmo método da 1.ª rodada: o hook chamado como programa, com o comando na entrada, HOME e pasta de máquina descartáveis; nada foi executado, e o botão de verdade não foi criado, tocado nem lido. O mesmo conjunto de 110 comandos rodou contra os hooks dos heads 6c2ac5e5, 1d0a2a8d e da base 8e2891ce, e no head novo também na raiz de um Forge de teste. Há comandos do conjunto que seguem recusados por outras regras (destino calculado em substituição); têm o mesmo código de saída na base.

## Vermelho antes do verde (revalidação)
`forge-testes --vermelho 1d0a2a8dc996affad269627325e75dc2edc15e33 --modulos test_mescla_botao_do_dono`, na cópia do QA, como root, saída 0. O head da cópia (be6a5275) é o 6c2ac5e5 mais o commit do parecer anterior.

    vermelho: base=1d0a2a8dc996 head=be6a52755d68 módulos=test_mescla_botao_do_dono (restrito por --modulos)
    revertidos à base: docs/hooks.md, docs/qa/v052-mescla-botao-do-dono.md, hooks/conformidade.py
    BotaoDoDono.test_copia_para_a_pasta_recusa · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_ler_apagar_e_o_resto_seguem_livres · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_valor_que_o_hook_nao_sabe_recusa · H=ok · B=falha · prova (asserção)
    ComOBotaoNoDisco.test_apagar_pelo_curinga_e_curinga_de_outros_seguem_livres · H=ok · B=falha · prova (asserção)
    contagem: não prova (passa na base)=8; prova (asserção)=4

Os 8 que passam na base guardam o que já estava certo no head anterior; contra a develop valem o vermelho da 1.ª rodada e os mutantes.

## Mutação (revalidação)
No CI do head passaram as quatro specs `tests/mutantes/v052-mescla-botao-do-dono.json`, `-2`, `-3` e `-4`: 54 mutantes (16, 14, 8 e 16), sem equivalente declarado. `bin/forge-mutante --cobertura --base 1d0a2a8dc996affad269627325e75dc2edc15e33` lista as condições mudadas como `coberta`; não rodei os mutantes à mão.

## CI no head (revalidação)
- ci: 6c2ac5e56f839b5156d5808c1101584adb1efb22 verde

`gh pr checks 2056` no head: as 10 partes da suíte, as 4 specs de mutação, `catraca (conferência)`, instalação, teto de pulados e as verificações de `bateria` passaram. Pendentes só `pareceres`, `bateria (espera parecer)` e `catraca (espera rótulo)`. `parecer-seguranca` está `fail` (parecer de outro papel, não lido aqui).

# Revalidação por delta 6c2ac5e5..5d3775d0 (E900.1508)

## Veredito da 3.ª rodada
Aprovado. Os casos novos que miram o botão recusam no head novo, os 34 comandos comuns que não o citam têm o mesmo resultado nos três heads e o conserto não trouxe defeito que bloqueie. Sobram dois recomendados de severidade baixa, que viram cartão: o que resta de A6 e um falso positivo novo (A7). Parte das sondas desta rodada não foi feita (seção "Não testado"). Os blocos de achados e de sondas da 2.ª rodada ganharam o rótulo da rodada; o texto deles não mudou.

afrouxamento real: não. Pela leitura do diff, o delta só acrescenta recusas: a segunda leitura do nome soma à primeira, o destino do `cp` e do `install` passa a ser conferido em todos os candidatos (o anterior entre eles) e a expressão do nome ganha um índice opcional. Contra a develop nenhum controle fica mais fraco, porque o delta só mexe nas constantes e nos dois métodos do botão.

## Achados
- A6 (recomendado) hooks/conformidade.py:2539 · fechado em parte: `cp -r <pasta>/. <máquina> -S bak` e `--suffix bak` passam (rc=0), como no head anterior; o docs/hooks.md declara só o caso do rsync. Exige o botão já na origem.
- A7 (recomendado) hooks/conformidade.py:2529 · falso positivo novo: pasta com trecho fixo e variável e nome com variável (`<pasta>/mescla-${a}/log-${b}`, `<pasta>/mes${m}/dados/${n}`) passa a recusar; a 2.ª leitura junta os dois em `mescla-*` ou `mes*`. O docs/hooks.md só declara o trecho fixo no nome.

## Sondas
- S14 · `cp -r` e `cp -rt` para a máquina com palavra que só parece a opção de destino (origem depois do `--`, valor do `-S`), com o botão na origem · espera: rc=2 pelo botão · obtido: rc=2 pelo botão
- S15 · nome com parêntese ou chave sem par entre aspas, com barra ou antes do fim fixo, e no valor padrão de um elemento (`${x[-1]:-...}`) · espera: rc=2 pelo botão · obtido: rc=2 pelo botão
- S16 · 34 comandos comuns de escrita e cópia que não citam o botão, em projeto e no Forge · espera: mesmo código e motivo da base e do head anterior · obtido: iguais nos 34
- S17 · `cp -r <pasta com o botão>/. <máquina> -S bak` e `--suffix bak` · espera: rc=2 · obtido: rc=0
- S18 · `echo x > <pasta>/mescla-${a}/log-${b}` e `<pasta>/mes${m}/dados/${n}` · espera: sem recusa · obtido: rc=2 pelo botão (no head anterior, rc=0)

## Achados anteriores (3.ª rodada)
| Achado | Situação no head 5d3775d0 |
|---|---|
| A1 | segue fechado: `test_copia_para_a_pasta_recusa` passa no HEAD |
| A2 a A5 | sem mudança: seguem declarados no `docs/hooks.md` |
| A6 | fechado em parte: o rsync está declarado; o `cp` com `-S` ou `--suffix` depois do destino segue passando sem declaração. Continua recomendado, porque o comportamento já vinha da base e exige o botão na origem |

## Critério → teste → resultado (3.ª rodada)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Palavra que parece a opção de destino não esconde a cópia para a máquina | `test_copia_para_a_pasta_recusa`, S14 | depois do `--`, valor do `-S` | passou; A6 recomendado |
| Nome opaco que identifica o botão recusa nas duas leituras | `test_valor_que_o_hook_nao_sabe_recusa`, S15 | sinal sem par entre aspas, índice com `-` | passou |
| Comando comum que não cita o botão não muda | `test_ler_apagar_e_o_resto_seguem_livres`, S16 e S18 | nome e pasta com variável | passou nos 34 comuns; A7 recomendado |
| Acessibilidade | n/a, sem interface | n/a | n/a |

## Sondas da 3.ª rodada: quem rodou e como
As sondas S14 a S18 são da instância anterior do QA, que parou sem veredito quando o hook recusou (R-VERIFY) uma chamada de sondagem. Essa chamada não foi refeita, e esta instância não rodou sonda nova. O que se fez aqui foi conferir os arquivos de casos e de resultados: 59 comandos (15 casos novos, 34 comuns e 10 de limite), cada um em projeto e na sessão do Forge, contra hooks iguais aos de 5d3775d0, 6c2ac5e5 e 8e2891ce. O script chama o hook como programa, com HOME e máquina descartáveis, sem executar o comando.

Dos 15 casos novos, 7 passam a recusar pelo botão só no head novo, 2 já recusavam no anterior e 6 são do lado livre, sem a recusa do botão (alguns recusados por outra regra, igual nos três heads).

## Não testado (3.ª rodada)
- Limites novos do `docs/hooks.md`: a escrita no texto do `trap`, o programa em variável, a opção de destino em variável e o parêntese ou chave sem par quando a pasta vem de substituição.
- O falso positivo novo declarado de copiar a pasta da máquina, com o destino na opção, para pasta que já tem arquivo com o nome.
- Alguns casos de `cp -t` com variável.
- O tempo das expressões.

## Vermelho antes do verde (3.ª rodada)
`forge-testes --vermelho 6c2ac5e56f839b5156d5808c1101584adb1efb22 --modulos test_mescla_botao_do_dono`, rodado nesta instância na cópia do QA, como root, saída 0. O head da cópia (69f24c97) é o 5d3775d0 mais o commit do parecer anterior.

    vermelho: base=6c2ac5e56f83 head=69f24c97fbcb módulos=test_mescla_botao_do_dono (restrito por --modulos)
    revertidos à base: docs/hooks.md, docs/qa/v052-mescla-botao-do-dono.md, hooks/conformidade.py
    BotaoDoDono.test_copia_para_a_pasta_recusa · H=ok · B=falha · prova (asserção)
    BotaoDoDono.test_valor_que_o_hook_nao_sabe_recusa · H=ok · B=falha · prova (asserção)
    contagem: não prova (passa na base)=10; prova (asserção)=2

## Mutação (3.ª rodada)
No CI do head passaram as quatro specs `tests/mutantes/v052-mescla-botao-do-dono.json`, `-2`, `-3` e `-4`: 61 mutantes (16, 14, 15 e 16), sem equivalente declarado. `bin/forge-mutante --cobertura --base 6c2ac5e56f839b5156d5808c1101584adb1efb22` saiu 0, com as duas condições mudadas como `coberta`; não rodei os mutantes à mão.

## CI no head (3.ª rodada)
- ci: 5d3775d0f111df1a0aab180355ee2e3684635eec verde

`gh pr checks 2056` no head: as 10 partes da suíte, as 4 specs de mutação, `catraca (conferência)`, instalação, teto de pulados, as verificações de `bateria`, `parecer-review` e `parecer-seguranca` passaram. Pendentes só `pareceres`, `bateria (espera parecer)` e `catraca (espera rótulo)`.
