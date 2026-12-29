---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpar-trava
commit: 1711e3efc7ce13009024f966d17e35483941c760
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, o limpar e a trava da limpeza geral (E900.776)

PR 1952. Ensaios em cópias fictícias, em pasta temporária, com `gh` e origin falsos.

- ci: 1711e3efc7ce13009024f966d17e35483941c760 verde

afrouxamento real: não. O limpar ganha uma recusa (trava ocupada ou que não abre) e nenhuma conferência anterior sai. A sobra muda de `.lixo/`, para o que o varrer lê, e o varrer confere de novo o que devolve. A cópia aninhada devolvida vai para `wt/<nome>` e passa a ser avaliada pela limpeza geral, com todas as conferências dela.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o limpar usa a mesma trava da varredura | CT-01 a CT-04, CT-09 | trava ocupada | passou |
| CA-2: dois limpar não se barram | CT-05, CT-06 | concorrência | passou |
| CA-3: trava que não pode ser criada segura a cópia | CT-07, CT-08 | pasta sem escrita | passou |
| CA-4: a sobra aninhada fica onde o varrer a lê | CT-10, CT-11 | cópia abaixo de `wt/` | passou |
| CA-5: o fechamento termina pendente e diz o que fazer | CT-12, CT-13 | limpeza pendente (código 3) | passou |

## Cenários e resultado real
| CT | Ensaio | Saída | Mensagem ou estado observado |
|---|---|---|---|
| 01 | limpar sozinho | 0 | `apaguei a cópia`; `.lixo/` vazio |
| 02 | limpar com outro processo na trava exclusiva | 2 | `outra limpeza em curso (varrer --apagar ou deps --selar)`, `nada foi apagado`; cópia intacta |
| 03 | o mesmo comando depois de solta a trava | 0 | cópia apagada |
| 04 | varrer --apagar no meio do limpar | 2 (varrer), 0 (limpar) | o varrer recusa e o limpar termina |
| 05 | dois limpar ao mesmo tempo, cópias diferentes | 0 e 0 | as duas saem |
| 06 | dois limpar na mesma cópia, três vezes | 0 e 2 | um apaga e o outro recusa; nada em `.lixo/` |
| 07 | trava ausente, pasta de estado que não pode ser criada | 2 | `não abri a trava da limpeza ([Errno 30] ...)`, `rode o mesmo comando uma vez fora do sandbox`; cópia intacta |
| 08 | pasta de estado existente, só de leitura, sem o arquivo | 2 | a mesma mensagem; arquivo não criado |
| 09 | trava que já existe, só de leitura no sandbox (a real da máquina, cópia fictícia) | 0 | o limpar apaga; conteúdo e data da trava iguais |
| 10 | aninhada: limpar morto logo após a troca de nome, com arquivo novo | varrer 0 | sobra em `wt/.lixo/`, volta como `wt/<nome>`, fica por ter arquivo novo |
| 11 | aninhada: limpar morto no meio da remoção | varrer 0 | `terminei .lixo/...-ok`; `.lixo/` vazio |
| 12 | `forge-fechar` completo, worktree, trava que não pode ser criada | 3 | merge (falso) feito, `worktree=pendente branch=pendente`, lista `forge-copia limpar <worktree>` e o motivo; repetido com a trava criável e o commit na develop, sai 0 |
| 13 | `forge-fechar --limpar` de PR fechado sem merge, mesma trava | 3 | `cópias apagadas=0`, `pendente, confira:`; o motivo sai do `forge-copia` acima; worktree intacta |

No ensaio 06, a mensagem de quem perde varia (a cópia sumiu durante a consulta, ou uma conferência falha sobre a pasta já em remoção). A trava dividida não põe os dois em fila, como a base, sem trava; fora do diff, sem achado.

## Automação e provas
- `python3 -m unittest tests.test_copia_limpar_trava tests.test_forge_copia`: 185 testes, OK.
- Vermelho antes do verde (`bin/forge-testes --vermelho`):

```
vermelho: base=ec310651ee09 head=1711e3efc7ce módulos=test_copia_limpar_trava (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-limpar-trava.md
test_aninhada_interrompida_na_janela_a_limpeza_geral_devolve_a_wt · H=ok · B=falha · prova (asserção)
test_aninhada_que_mudou_na_janela_ou_noutra_particao_fica_na_pasta_dela · H=ok · B=ok · não prova (passa na base)
test_com_a_limpeza_geral_em_curso_a_copia_fica_e_depois_sai · H=ok · B=falha · prova (asserção)
test_durante_o_limpar_a_limpeza_geral_recusa_e_a_trava_solta_no_fim · H=ok · B=falha · prova (asserção)
test_so_leitura_como_no_sandbox_serve_e_dois_limpar_nao_se_barram · H=ok · B=ok · não prova (passa na base)
test_sobra_da_copia_aninhada_a_limpeza_geral_termina · H=ok · B=falha · prova (asserção)
test_trava_que_nao_abre_segura_a_copia · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=5
```

Os dois que passam na base guardam o que não pode mudar; os mutantes declarados da trava dividida, da abertura só para leitura e da volta à pasta de origem os têm como prova.

- Mutação: a do CI, verde nas três specs do diff. `bin/forge-mutante --cobertura --base ec310651ee0971145502711511a7781c49158944` lista as duas condições novas como cobertas e nenhuma sem mutante.

## Não verificado
- Suíte inteira e mutação locais: valem as do CI.
- Worktree aninhada interrompida (registro `prunable`): não ensaiada; o autor a declara ensaiada à mão.
- `deps --selar` real ao mesmo tempo: ensaiada só a trava exclusiva, pela mesma função que ele chama.
- Os ensaios 12 e 13 usam `gh`, `forge-check` e merge falsos.
