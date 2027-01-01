---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-antes-de-ligar
commit: 4a97e01e2a58d7266d3089aba3d5198c3b4ccb00
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, consertos da mescla automática antes de ligar (E900.1431, PR 2042)

Aprovado. Com o botão desligado ou sem registro gravável, o disparo para antes de abrir PR; a repetição chamada à mão disputa a trava global; o caminho feliz segue juntando na pasta de teste. O ensaio e o fechamento comum, sem a opção, saem como na develop.

afrouxamento real: não. O botão é lido em mais um ponto (início) e segue relido nos passos 3c e 6, o registro passou a ser exigido no início e no passo 6, e a opção de repetição deixou de dispensar a trava. O mutante do passo 3c trocou de teste porque o teste antigo agora para no início; ele segue morto no CI.

- ci: 4a97e01e2a58d7266d3089aba3d5198c3b4ccb00 verde

## Achados
- A1 (recomendado) bin/forge-fechar:465 · a guarda de arquivo comum do registro não tem teste de fila: retirada numa cópia, os 3 testes de registro seguem verdes. No head a fila é recusada (sonda S1); falta só o teste que segure isso.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Botão desligado, sem PR aberto: para sem abrir PR | test_botao_desligado_para_antes_de_abrir_o_pr | sem o arquivo do botão | passou; cai na base |
| Botão desligado depois do início | test_botao_desligado_depois_do_inicio_para_na_elegibilidade | releitura no 3c | passou; guarda de regressão |
| Registro sem escrita: para sem juntar | test_registro_em_pasta_sem_escrita_para_antes_de_mudar; sonda S2 | pasta e arquivo sem permissão | passou; cai na base |
| Registro que é pasta ou link | test_registro_que_e_pasta_ou_link_para_antes_de_mudar | não é arquivo comum | passou; cai na base |
| Registro que deixa de gravar na espera | test_registro_que_deixa_de_gravar_durante_a_espera_para_o_merge | releitura no passo 6 | passou; cai na base |
| Repetição à mão respeita a trava global | test_a_opcao_de_repeticao_a_mao_nao_pula_a_trava_global; sonda S3 | trava de outra rodada | passou; cai na base |
| Repetição do próprio pai segue até juntar | test_o_recomeco_do_pai_que_tem_a_trava_segue_ate_juntar | trava herdada | passou; guarda de regressão |
| Caminho feliz com o botão ligado na pasta de teste | test_o_recomeco_do_pai_que_tem_a_trava_segue_ate_juntar e, no CI, a suíte do disparo | junção com `gh` falso | passou |
| Ensaio e fechamento comum iguais aos da develop | test_desligada_o_ensaio_segue; sondas S4 a S6 | sem a opção e `--dry-run` | iguais |

## Sondas
- S1 · fila no lugar do registro, botão ligado · espera: parar no início sem travar · obtido: código 1 no passo 0, nenhuma chamada que muda o PR
- S2 · registro somente leitura, sem a capacidade que ignora permissão · espera: parar no início · obtido: código 1 no passo 0, nenhuma chamada que muda o PR
- S3 · repetição à mão com o descritor 9 já aberto no arquivo da trava, trava de outra rodada · espera: parar · obtido: código 1 no passo 3c, nenhuma junção
- S4 · fechamento sem a opção, com e sem botão, develop contra head · espera: igual · obtido: saída, erros, chamadas e pasta do botão iguais, salvo o nome do log
- S5 · ensaio sem a opção, com e sem botão, develop contra head · espera: igual · obtido: iguais, salvo o nome do log
- S6 · ensaio com a opção, botão ligado e desligado, develop contra head · espera: igual · obtido: iguais, salvo o nome do log

## Vermelho antes do verde
`bin/forge-testes --vermelho 99ab4acc2cae4c77cfad0a7b3a6d2b03c5bd0c6e --modulos test_mescla_antes_de_ligar,test_fechar_disparo`, saída 0 (rodada como root, como a própria ferramenta avisa):

```
vermelho: base=99ab4acc2cae head=4a97e01e2a58 módulos=test_mescla_antes_de_ligar,test_fechar_disparo (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-mescla-antes-de-ligar.md
contagem: não prova (passa na base)=27; prova (asserção)=8
```

As 8 provas, todas `H=ok · B=falha`:
- Disparo: test_botao_de_outro_usuario_conta_como_desligado, test_link_para_um_arquivo_que_diz_ligada_conta_como_desligado, test_sem_o_arquivo_do_dono_o_disparo_esta_desligado
- AntesDeLigar: test_a_opcao_de_repeticao_a_mao_nao_pula_a_trava_global, test_botao_desligado_para_antes_de_abrir_o_pr, test_registro_em_pasta_sem_escrita_para_antes_de_mudar, test_registro_que_deixa_de_gravar_durante_a_espera_para_o_merge, test_registro_que_e_pasta_ou_link_para_antes_de_mudar

Dos 8 testes novos, 3 passam também na base: o ensaio com o botão desligado, o desligamento depois do início e o recomeço do pai. Eles guardam comportamento que não podia mudar, por isso não têm como cair na base.

## Mutação
`bin/forge-mutante tests/mutantes/v052-mescla-antes-de-ligar.json`, saída 0 (`rev=4a97e01e2a58`): 8 de 8 morreram.

```
morreu · bin/forge-fechar:468 (botão no início)
morreu · bin/forge-fechar:468 (registro no início)
morreu · bin/forge-fechar:468 (ensaio não pede o botão)
morreu · bin/forge-fechar:3209 (registro no passo 6)
morreu · bin/forge-fechar:465 (abrir o registro para escrita)
morreu · bin/forge-fechar:465 (link não serve de registro)
morreu · bin/forge-fechar:3286 (repetição à mão não pula a trava)
morreu · bin/forge-fechar:3286 (recomeço trava no descritor herdado)
```

`bin/forge-mutante --cobertura --base 99ab4acc2cae4c77cfad0a7b3a6d2b03c5bd0c6e`: nenhuma linha sem cobertura. A spec `tests/mutantes/v052-mescla-automatica.json`, editada no PR, passou no CI do mesmo sha.

## Fora deste parecer
- As ideias A4, A6 e A7 do QA do PR 2034 (junção sem linha no registro, develop vermelha no mesmo sha, PR de fork sem mensagem) ficam como estavam: o diff não toca nenhuma das três.
- Limite do conserto: a prova do registro é abrir o arquivo para acrescentar. Disco cheio depois disso não foi ensaiado; a escrita que falha segue dando só o aviso.
- Nenhuma junção de verdade e nenhum arquivo do botão fora de HOME de teste.
