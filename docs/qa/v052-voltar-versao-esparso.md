---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 2
bugs_baixos: 3
data: 2026-12-25
---
# QA: v052, `forge voltar-versao` registra só o que o git já tinha (PR 1784, E900.379)

**Reprovado**, por um defeito provado na volta comum (A1) e pela mutação vermelha no CI do head (A2). Parecer de quem não escreveu a entrega, só sobre o delta `de5712205..e7eb8ad9c`; o que já estava aprovado não foi refeito. **Afrouxamento real: não.** Em relação à develop, o registro da volta só ficou mais restrito e nenhuma regra, invariante ou asserção saiu; o A2 é um teste que deixou de provar a guarda dele, e o CI o barra.

- ci: e7eb8ad9c2f8af87e8847cf4c7f8a18e0a4c9121 vermelho

Rodada do head de código terminada: suíte (10 partes), instalação, catraca, teto de pulados e a mutação da spec da v052 verdes; `mutação (specs do diff) (tests/mutantes/v049-atualizar-grava-git-neutro-4.json)` vermelha (job 160372784996), e `bateria` vermelha em consequência.

## Achados
- A1 (bloqueante) bin/forge-voltar-versao:56 · arquivo do `.forge/` cujo conteúdo saiu de uma mesclagem do próprio git é citado como fora do registro, sem nada escondido: a leitura do histórico não mostra o conteúdo do commit de mesclagem. A develop não avisa nada.
- A2 (bloqueante) bin/forge-voltar-versao:87 · o filtro novo por conteúdo encobre o teste da guarda "o arquivo local que a volta pula não entra no registro": o mutante dela (spec v049-atualizar-grava-git-neutro-4) sobreviveu no CI; o teste precisa voltar a prová-la.
- A3 (recomendado) bin/forge-voltar-versao:56 · o mesmo aviso falso do A1 com `log.showroot=false`, para arquivo que não mudou desde o primeiro commit.
- A4 (recomendado) bin/forge-voltar-versao:91 · a mensagem não é clara para quem não programa: "o git foi instruído a não olhar" e "o conteúdo guardado" não dizem o que houve nem o que fazer com o arquivo.
- A5 (recomendado) bin/forge-voltar-versao:84 · segue aberto: com o esparso ligado em git 2.31 a 2.33, `--sparse` não existe e a volta falha no `git add`. Não reproduzido (só há git 2.53).

## Achado anterior
O recomendado do parecer anterior sobre `sparse.expectFilesOutsideOfPatterns` fica fechado: o arquivo marcado agora é citado.

## Defeito A1 (média)
Passos, em repositório de brinquedo:
1. `.forge/config.json` é mudado em linhas diferentes por duas branches, e o git mescla sozinho na `develop`.
2. O ponto de retorno é criado; a atualização muda só `.forge/versao` e é mesclada.
3. `forge voltar-versao`.

- Esperado: o mesmo registro e a mesma mensagem da develop.
- Obtido: o mesmo registro (`M .forge/versao`) e saída 0, mais "Ficaram fora do registro (...) confira antes de salvar: .forge/config.json", com o arquivo igual ao que está no git. A frase "nunca esteve nele" é falsa.
- Numa cópia do script, `git log --root -m` nessa leitura tirou o aviso nos casos A1 e A3. Se a correção passar a comparar só com o conteúdo de antes da atualização (o ponto já guarda `head_antes`), o caso de mesclagem também precisa de teste. Dono: `devops-engineer`.

## Perguntas do brief
| Pergunta | Resposta |
|---|---|
| A volta comum, sem esparso, registra o mesmo com a mesma mensagem? | Sim no projeto atualizado por merge ou squash sem arquivo vindo de mesclagem; **não** no caso A1 (registro igual, mensagem com aviso falso). |
| Atualização ainda não registrada? | Igual à develop: não mesclada volta para a branch de antes; mudança sem commit é recusada sem mexer; branch de atualização sem commit diz que já está como antes. |
| Conteúdo nunca registrado fica fora e é citado? | No caso dos testes do autor, fica fora e o caminho é citado; a explicação é técnica (A4). |
| Cada condição nova tem mutante? | Sim: `bin/forge-mutante --cobertura --base de5712205` dá todas cobertas. |

## Cenários rodados (script do head e o da base `e564fef2`, comparados)
| Cenário | Resultado |
|---|---|
| Atualizado e mesclado por merge | registro e mensagem iguais |
| Atualizado e mesclado por squash | iguais |
| Conteúdo de mesclagem, mudado pela atualização | iguais |
| Conteúdo de mesclagem, não mudado pela atualização | **mensagem diferente (A1)** |
| `log.showroot=false` | **mensagem diferente (A3)** |
| Não mesclada; mudança sem commit; branch sem commit | iguais |
| Atualização feita a partir de branch de trabalho, com squash | iguais |

## Critério, teste e resultado
| Critério | Teste (`tests/test_voltar_versao_esparso.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.373: escondido fica fora e é citado | `test_escondido_com_o_esparso_ligado_depois_...`, `test_escondido_dentro_do_cone_e_ausente_...` | marca que some ou fica | passou; vermelho no head anterior |
| E900.373: sem nada a registrar, cita o que ficou | `test_sem_nada_a_registrar_e_com_arquivo_de_fora_...` | registro vazio | passou; vermelho no head anterior |
| Sem escondido, mensagem de hoje | `test_sem_arquivo_escondido_a_mensagem_nao_muda` | n/a | passou, mas não cobre conteúdo de mesclagem (A1) |
| Fim de linha e atalho não contam como novos | `test_fim_de_linha_do_windows_*`, `test_atalho_versionado_nao_e_citado` | filtros do git | passou (guarda) |
| Arquivo local pulado fica fora do registro | `test_arquivo_local_que_a_volta_pula_nao_entra_no_registro` | arquivo não versionado | passa, mas não prova (A2) |

## Execução
Testes locais no head (`test_voltar_versao_esparso`, `test_atualizar_grava_git_neutro`, `test_sessao_versao_carregada`): 46, todos verdes.

Vermelho antes do verde (`bin/forge-testes --vermelho de5712205... --modulos test_voltar_versao_esparso`):

```
vermelho: base=de5712205584 head=e7eb8ad9c2f8 módulos=test_voltar_versao_esparso (restrito por --modulos)
test_escondido_com_o_esparso_ligado_depois_e_fora_do_cone_nao_entra_no_registro · H=ok · B=falha · prova (asserção)
test_escondido_dentro_do_cone_e_ausente_do_disco_nao_entra_no_registro · H=ok · B=falha · prova (asserção)
test_marca_posta_a_mao_fica_fora_do_git_add_e_do_registro · H=ok · B=falha · prova (asserção)
test_sem_nada_a_registrar_e_com_arquivo_de_fora_a_mensagem_o_cita · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=9; prova (asserção)=4
```

Mutação: o `bin/forge-mutante` local não rodou ("a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado"); a prova é a do CI, acima. Anotação do job vermelho:

```
sobreviveu · guarda: voltar-versao: o arquivo local que a volta pula não entra no registro · spec: tests/mutantes/v049-atualizar-grava-git-neutro-4.json · bin/forge-voltar-versao:49
```

Acessibilidade e E2E de tela: n/a (comando de terminal).
