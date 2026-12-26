---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: 991f980e8566c10652a4a89525d416155c650a4d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-25
---
# QA: v052, `forge voltar-versao` registra só o que o projeto tinha antes da atualização (PR 1784, E900.403)

**Aprovado.** Os dois bloqueantes do parecer anterior estão fechados; ficam dois recomendados de severidade baixa, para cartão. Parecer de quem não escreveu a entrega, só sobre o delta `e7eb8ad9c..991f980e8` (E900.395 e E900.399); o que já estava aprovado não foi refeito. **Afrouxamento real: não.** Em relação à develop, o registro da volta só ficou mais restrito, o que fica de fora é citado, e nenhuma regra, invariante ou asserção saiu.

- ci: 991f980e8566c10652a4a89525d416155c650a4d verde

Lido pelos check-runs do head: suíte (10 partes), instalação, catraca, teto de pulados e as três mutações (as duas specs da v052 e a spec 4 da v049) verdes. Só `bateria` e `pareceres` esperavam parecer.

## Achados
- A1 (recomendado) bin/forge-voltar-versao:94 · quando o git não lê o commit de antes (ponto sem ele, ou commit ausente da cópia), tudo fica de fora e a mensagem diz que os arquivos não estavam salvos assim; o certo é dizer que não deu para conferir.
- A2 (recomendado) bin/forge-voltar-versao:87 · segue aberto: com o esparso ligado em git 2.31 a 2.33, `--sparse` não existe e a volta falha no `git add`. Não reproduzido (só há git 2.53).

## Bloqueantes da rodada anterior (QA)
| Achado | Situação |
|---|---|
| Aviso falso para conteúdo vindo de mesclagem do git | Fechado. A comparação é com o conteúdo do commit de antes; teste próprio e sonda dão registro e mensagem iguais aos da develop. |
| Teste da guarda do arquivo local pulado deixou de prová-la | Fechado. O teste afirma que o `local.md` não é citado, e a mutação da spec 4 da v049 está verde no CI. |

Recomendados anteriores: o do `log.showroot=false` e o da mensagem pouco clara estão fechados; o do git 2.31 a 2.33 segue (A2).

## Perguntas do brief
| Pergunta | Resposta |
|---|---|
| A comparação com o de antes deixa entrar no registro algo que a pessoa não queria? | Nos casos rodados, não: só entra conteúdo igual ao que o commit de antes tinha no caminho (lido pelos filtros do git ou byte a byte). Conteúdo que o git teve em outra época já não vale. |
| Deixa de fora algo sem avisar? | Não nos casos rodados: tudo que é restaurado e não é registrado aparece na lista. |
| A mensagem diz o que de fato aconteceu com o arquivo? | Sim quanto ao arquivo: continua no computador, com a cópia de antes no lugar do que havia. O motivo sai errado só no caso A1. |
| A guarda antiga segue provada por teste? | Sim (mutação da spec 4 da v049 verde no CI). |

## Sondas (script do head e o da develop `e564fef2`, em repositório de brinquedo)
| Cenário | Resultado |
|---|---|
| Conteúdo de mesclagem, mudado ou não pela atualização | registro e mensagem iguais |
| `log.showroot=false` | iguais |
| Arquivo com `assume-unchanged` e texto só local | mesmo registro; o head passa a citar o arquivo |
| Nome com acento, espaço, colchete e dois-pontos | registrado no head |
| Commit de antes ausente | a develop registra; o head não registra nada, cita todos e conclui (A1) |

## Critério, teste e resultado
| Critério | Teste (`tests/test_voltar_versao_esparso.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.395: só o conteúdo de antes entra | `test_conteudo_antigo_escondido_*` (2) | conteúdo que o caminho já teve | passou; vermelho na base |
| E900.395: mesclagem sem aviso | `test_conteudo_que_veio_de_mesclagem_entra_sem_aviso` | histórico com mesclagem | passou; vermelho na base |
| E900.395: fim de linha gravado no git | `test_fim_de_linha_do_windows_gravado_no_git_entra_no_registro` | arquivo que só existiu com CRLF | passou; vermelho na base |
| E900.395: sem o commit de antes, fica fora | `test_ponto_sem_o_commit_de_antes_deixa_tudo_fora_e_citado`, `test_sem_o_commit_e_com_a_leitura_que_falha_...` | ausente, vazio, inexistente, leitura vazia | passou |
| E900.399: mensagem não nega a troca do conteúdo | `sem_o_texto_no_registro` (nos casos de arquivo escondido) | n/a | passou; vermelho na base |
| Guarda antiga do arquivo local | `test_arquivo_local_que_a_volta_pula_nao_entra_no_registro` | arquivo não versionado | passou |

## Execução
Testes locais no head (`test_voltar_versao_esparso`, `test_atualizar_grava_git_neutro`, `test_sessao_versao_carregada`): 51, todos verdes.

Vermelho antes do verde:

```
vermelho: base=e7eb8ad9c2f8 head=991f980e8566 módulos=test_voltar_versao_esparso,test_atualizar_grava_git_neutro (restrito por --modulos)
test_conteudo_antigo_escondido_dentro_do_cone_e_ausente_fica_fora · H=ok · B=falha · prova (asserção)
test_conteudo_antigo_escondido_e_fora_do_cone_fica_fora · H=ok · B=falha · prova (asserção)
test_conteudo_que_veio_de_mesclagem_entra_sem_aviso · H=ok · B=falha · prova (asserção)
test_escondido_com_o_esparso_ligado_depois_e_fora_do_cone_nao_entra_no_registro · H=ok · B=falha · prova (asserção)
test_escondido_dentro_do_cone_e_ausente_do_disco_nao_entra_no_registro · H=ok · B=falha · prova (asserção)
test_fim_de_linha_do_windows_gravado_no_git_entra_no_registro · H=ok · B=falha · prova (asserção)
test_ponto_sem_o_commit_de_antes_deixa_tudo_fora_e_citado · H=ok · B=falha · prova (asserção)
```

Mutação: `bin/forge-mutante --cobertura --base e7eb8ad9c...` dá cobertas as três linhas de guarda mudadas. O `bin/forge-mutante` local não rodou, em duas tentativas ("CPU estrangulada no cgroup. Nada foi executado"); a prova é a do CI, acima.

Acessibilidade e E2E de tela: n/a (comando de terminal).
