---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-destino-conferido
commit: 7c33ca9674c7547a24f790ca788a714609c5e988
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052, volta de versão confere o destino (E900.485, PR 1815)

**Veredito:** aprovado, com um achado recomendado. **Afrouxamento real: não.** No delta, as recusas só aumentaram, o módulo de teste só ganhou casos e nenhuma asserção saiu. As specs antigas de mutação acompanham as linhas que mudaram.

Reavaliação do delta `27e0b85230d3260f0a1bfd3cd52d906eda9c36e6..7c33ca9674c7547a24f790ca788a714609c5e988`. O item é reservado.

- ci: 7c33ca9674c7547a24f790ca788a714609c5e988 verde

Lido no `gh pr checks 1815`: suíte, instalação, catraca, teto de pulados e a mutação das 4 specs do diff passaram; pendente só o check que espera parecer.

## Achados
- A4 (recomendado) bin/forge-voltar-versao:105 · em arranjo artificial, em que a própria cópia cria uma pasta no lugar de outro arquivo, a volta para com erro técnico, com o plugin já trocado e parte copiada, sem gravar fora de `.forge/`. A `develop` gravava dentro da pasta. Falta uma mensagem.

## Achados do parecer anterior
| Achado | Situação | Como foi conferido |
|---|---|---|
| A1 | fechado | a sonda anterior, rodada de novo: recusa antes de trocar o plugin, sem gravar nada |
| A2 | fechado | a segunda recusa orienta só o pedido de ajuda ao Jarvis |
| A3 | fechado | com o HEAD destacado, a pessoa volta ao commit de antes e a branch nova some |

## Critério → teste → resultado
| Critério (E900.482) | Teste (`tests/test_voltar_versao_destino.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Destino que é pasta recusa | `test_destino_que_e_pasta_recusa_sem_mudar_nada` | lugar final da cópia | passou |
| A cópia não acrescenta nome ao destino | `test_a_copia_nunca_grava_dentro_de_um_destino_que_e_pasta` | pasta no destino | passou |
| Segunda recusa volta ao ponto de partida | `test_recusa_na_branch_nova_volta_ao_commit_de_antes_com_o_head_solto`, `test_recusa_na_branch_nova_com_a_develop_em_outra_copia` | HEAD destacado; `develop` em outra cópia | passou |
| Orientação certa em cada momento | `test_recusa_fora_da_develop_sugere_ir_para_ela` e os dois acima | na `develop`, fora dela, sem ela | passou |

## Respostas do brief
**Alguma volta comum passou a ser recusada?** Não nas que foram exercitadas. Arquivo que virou pasta, arquivo marcado que virou pasta e atalho para arquivo dentro de `.forge/` se comportam como na `develop`. A recusa nova alcança o destino em que a cópia não iria para o próprio arquivo.

**As voltas comuns seguem iguais à `develop`?** Sim nos 9 casos comparados (saída, código, disco, registro, branch e árvore): mesclada com e sem a branch da atualização, não mesclada, com filtro, filtro e marca, esparsa, arquivo escondido nas duas marcas e escondido com esparsa.

**Mutação:** vale o CI do head; não rodada à mão.

## Vermelho antes do verde
`forge-testes --vermelho 27e0b85230d3260f0a1bfd3cd52d906eda9c36e6 --modulos test_voltar_versao_destino`, só as linhas que provam e a contagem (os nomes sem o prefixo do módulo e da classe):

```
vermelho: base=27e0b85230d3 head=7c33ca9674c7 módulos=test_voltar_versao_destino (restrito por --modulos)
test_a_copia_nunca_grava_dentro_de_um_destino_que_e_pasta · H=ok · B=falha · prova (asserção)
test_destino_que_e_pasta_recusa_sem_mudar_nada · H=ok · B=falha · prova (asserção)
test_recusa_fora_da_develop_sugere_ir_para_ela · H=ok · B=falha · prova (asserção)
test_recusa_na_branch_nova_com_a_develop_em_outra_copia · H=ok · B=falha · prova (asserção)
test_recusa_na_branch_nova_volta_ao_commit_de_antes_com_o_head_solto · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=8; prova (asserção)=5
```

Os 8 que passam na base são os da volta anterior, já aceitos.

## Cenários e resultado real
| Cenário | Resultado |
|---|---|
| Quatro módulos da volta de versão, no head | 45 testes, `OK` |
| `forge-mutante --cobertura --base 27e0b85230d3260f0a1bfd3cd52d906eda9c36e6` | linhas de condição mudadas todas `coberta` |

As sondas usaram só repositório de brinquedo, com a troca do plugin simulada.
