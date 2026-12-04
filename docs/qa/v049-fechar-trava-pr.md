---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-pr
commit: d0200514d008aa7aa5cc13f0b3ffd08f4b2aa364
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 trava por PR no forge-fechar (E1.185, PR 1176, I-152)

- ci: d0200514d008aa7aa5cc13f0b3ffd08f4b2aa364 verde

`gh pr checks 1176`: todos os checks do head concluídos e verdes (suíte 1/10 a 10/10, instalação, pareceres, passos, catraca, teto de pulados); só pulam os de push na develop. Suíte inteira não rodada aqui (ordem do dono).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Segunda sessão simultânea para com 4, sem passo | test_segunda_sessao_ao_mesmo_tempo_para_com_4_e_depois_do_merge_tambem (dois processos reais) | sessão viva | passou |
| Depois do merge a trava vira `mesclado`; a rodada normal para com 4 e aponta o --limpar | mesmo teste; test_mesclado_recente_para_e_o_limpar_segue_e_apaga | 24 h | passou |
| `mesclado` com mais de 24 h vence | test_mesclado_de_mais_de_24_h_vence | 86401 s | passou |
| Pid inexistente e pid reciclado liberam | test_trava_de_pid_que_nao_existe_e_liberada; test_pid_reciclado_com_outra_hora_de_inicio_e_trava_morta | hora de início diferente, `vivo` | passou |
| Outro espaço de pids prende até 6 h | test_outro_espaco_de_pids_prende_ate_6_h | 60 s e 21601 s | passou |
| Trava ilegível para | test_trava_ilegivel_para | texto livre, pid não numérico | passou |
| Recomeço do 2b herda a do pai | test_recomeco_do_2b_herda_a_trava_do_pai | só com FORGE_FECHAR_LOTE_PAI igual ao PPID | passou |
| Liberação disputada (troca e falha da movimentação) | test_trava_tomada_por_outra_sessao_na_liberacao_volta_ao_lugar; test_liberacao_que_falha_duas_vezes_para | corrida na liberação | passou |
| Parada solta a própria trava; pasta não criável para com 1 | test_parada_solta_a_propria_trava; test_pasta_da_trava_que_nao_cria_para_com_1 | pasta inexistente | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho a9fa23d74c7bdcbbf8d707ac57d9a11a533ea817 --modulos test_fechar_trava_pr`, saída 0:
```
vermelho: base=a9fa23d74c7b head=d0200514d008 módulos=test_fechar_trava_pr (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-trava-pr.md
contagem: não prova (passa na base)=2; prova (asserção)=10
```
Os 2 que passam na base (`test_mesclado_de_mais_de_24_h_vence`, `test_parada_solta_a_propria_trava`) guardam regressão (o limite não pode prender, a parada não deixa trava); os 10 restantes provam a regra.

## Mutantes (spec 1 e 2, M1 a M15)
`bin/forge-mutante tests/mutantes/v049-fechar-trava-pr.json tests/mutantes/v049-fechar-trava-pr-2.json`, saída 0, carga 3,5 antes de rodar:
```
M1 a M13 · morreu
M14 · morreu · bin/forge-fechar:2059 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M15 · morreu · bin/forge-fechar:2069 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
```
Nenhum sobrevivente. `--cobertura --base` devolve "não coberto: bin/forge-fechar" (a ferramenta só lê condição Python); conferi à mão as guardas do diff (condições da trava, pid, espaço de pids, mesclado, ilegível, 2b, liberação atômica, marcar_mesclado, soltar no fim): cada uma tem mutante.

## Observação
Não encontrei defeito. Sem HOME, a trava cai no git-common-dir, onde clones distintos não se veem (limite descrito no cabeçalho do script, como o de máquinas distintas).
