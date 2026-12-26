---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-mensagem-so-data
commit: f4bbf646a3dd8cfde94d63c0af649aed407d2e37
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, mensagem da atualização quando pode ser só a data (E900.309, PR 1779)

Base `b1176a7f22579c7e301151220ad962e7377037e6`. O parecer é da E900.288. Afrouxamento real: não. A decisão de recusar é a mesma nos dois comandos, só o texto muda num caso; o diff não remove teste nem toca `tests/config.json`.

- ci: f4bbf646a3dd8cfde94d63c0af649aed407d2e37 verde

## Achados
- A1 (recomendado) bin/forge_versoes.py:601 · com core.filemode=false e bit de execução só no disco, mudar só a data ainda dá a mensagem antiga, que oferece desfazer, com git status limpo; o modo deveria ser ignorado aí. Reproduzido; não piora a develop.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: só a data, a recusa manda `git status` e repetir, sem desfazer | `FiltroDoProjeto.test_so_a_data_mudada_manda_reler_com_o_git_status_e_nao_desfazer`; sonda | data passada e futura, inode novo, `trustctime=false`, `checkStat=minimal` | passou |
| CA-1 com `core.filemode=false` | sonda | bit de execução no disco, índice 100644 | falhou (A1) |
| CA-2: mudança real segue com a mensagem de hoje | `FiltroDoProjeto.test_mudanca_real_segue_com_a_mensagem_de_hoje`; sonda | outro tamanho, fora do filtro, modo, apagado, novo, índice, junto da data | passou |
| CA-3: leitura que falha não ganha a dica | `FiltroDoProjeto.test_o_que_nao_se_le_nao_ganha_a_dica` | estado ilegível, arquivo que sumiu | passou |

## Cenários e resultado real
Sondas em repositório de brinquedo com filtro `clean`/`smudge` obrigatório: ler a recusa, fazer o que ela manda, rodar de novo.

| Cenário | 1ª leitura | Depois do passo da pessoa |
|---|---|---|
| só a data (passada, futura, regravado igual) | mensagem nova | `git status` limpo, a atualização passa |
| troca real do mesmo tamanho | mensagem nova | `git status` lista; o `git stash` da mensagem deixa passar e o `pop` devolve |
| outro tamanho | mensagem de hoje | segue recusado |
| arquivo novo, sozinho ou junto da data | mensagem de hoje | o `git stash` da mensagem deixa passar e o `pop` devolve |
| mudança no índice | mensagem de hoje | segue recusado |
| mudança guardada no stash (árvore limpa) | passa | nada a fazer |
| stash devolvido | mensagem de hoje | segue recusado |

Nomes na recusa: acento, aspas e barra invertida saem como estão; nome fora do UTF-8 sai escapado (`caf\xe9.txt`). O diff não muda essa listagem e não abre PR.

Na troca real do mesmo tamanho a mensagem nova não oferece descartar. É o que o corpo do PR declara, e salvar e pôr de lado resolvem.

## Testes
- `python3 -m unittest tests.test_atualizar_git_neutro`: 38 testes, OK.
- `bin/forge-testes --vermelho b1176a7f22579c7e301151220ad962e7377037e6 --modulos test_atualizar_git_neutro`:

```
FiltroDoProjeto.test_so_a_data_mudada_manda_reler_com_o_git_status_e_nao_desfazer · H=ok · B=falha · prova (asserção)
FiltroDoProjeto.test_o_que_nao_se_le_nao_ganha_a_dica · H=ok · B=erro · prova (API ausente)
FiltroDoProjeto.test_mudanca_real_segue_com_a_mensagem_de_hoje · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=36; prova (API ausente)=1; prova (asserção)=1
```

O teste de mudança real passa na base por desenho: guarda o que não podia mudar.

## Mutantes
- `bin/forge-mutante --cobertura --base b1176a7f22579c7e301151220ad962e7377037e6`: todas as condições mudadas saem `coberta` (`bin/forge-atualizar:80`, `bin/forge-upgrade:197`, `bin/forge_versoes.py:592, 593, 596, 601, 602`). A lista cobre ainda a chamada da dica, o desfazer acrescentado e o retorno da leitura que falha.
- A rodada é a do CI neste head: `mutação (specs do diff) (tests/mutantes/v052-atualizar-mensagem-so-data.json)` passou. Não rodei a mutação na máquina local.
- As trocas das specs já existentes que miram os três arquivos mudados continuam casando uma vez cada.

## Limites
Sondas em Linux; `core.filemode=false` foi simulado pela config, não por sistema de arquivos montado.
