---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-destino-conferido
commit: d5b9136b14399f0f942e9ebdfd3e758323363007
parecer: reprovado
escopo: completo
bugs_criticos: 1
bugs_altos: 0
bugs_medios: 2
bugs_baixos: 0
data: 2026-12-26
---
# QA: v052, volta de versão confere o destino (E900.480, PR 1815)

**Veredito:** reprovado, por um achado bloqueante. **Afrouxamento real: não.** Em relação à `develop`, a volta ganhou uma recusa e nenhuma asserção ou guarda saiu. As duas specs antigas de mutação só acompanham as linhas que mudaram.

O item é reservado. Os passos do achado bloqueante vão no relatório reservado, não aqui, e não há arquivo em `docs/qa/bugs/` pelo mesmo motivo.

- ci: d5b9136b14399f0f942e9ebdfd3e758323363007 verde

Lido no `gh pr checks 1815`: suíte, instalação, catraca, teto de pulados e a mutação das 3 specs do diff passaram; pendentes só os checks que esperam parecer.

## Achados
- A1 (bloqueante) bin/forge-voltar-versao:87 · a conferência não cobre o caminho final da cópia em todos os casos; reproduzido em projeto de brinquedo, contra o que o PR promete. Detalhe no relatório reservado.
- A2 (recomendado) bin/forge-voltar-versao:92 · na segunda recusa o plugin já voltou, e a orientação de ação não vale para esse momento. Na segunda recusa, orientar só o pedido de ajuda ao Jarvis.
- A3 (recomendado) bin/forge-voltar-versao:145 · com o HEAD destacado, a recusa na branch nova não volta ao commit de antes: a pessoa fica na `develop`, e a mensagem não diz isso.

## Critério → teste → resultado
| Critério (E900.475) | Teste (`tests/test_voltar_versao_destino.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| A volta só grava dentro de `.forge/` | `test_pasta_do_destino_fora_da_forge_recusa_sem_mudar_nada`, `test_arquivo_de_destino_fora_da_forge_recusa_exista_ou_nao`, `test_a_propria_pasta_forge_fora_do_projeto_recusa` | pasta, arquivo, raiz | testes passam; **critério não atendido (A1)** |
| Recusa antes de trocar o plugin, sem mudar nada | os mesmos três | plugin, branch, arquivos | passou |
| Conferência repetida na branch nova | `test_atalho_so_na_develop_recusa_antes_de_copiar` | branch de antes sem a base | passou com branch; ver A3 |
| Caminhos escapados | `test_nome_recusado_sai_escapado` | caractere de controle | passou |
| Não recusar o que é legítimo | `test_atalho_que_fica_dentro_da_forge_volta`, `test_o_que_nao_seria_copiado_nao_faz_recusar`, `test_atualizacao_nao_mesclada_nao_copia_e_nao_confere` | o que não se copia | passou |

## Respostas do brief
**As voltas comuns seguem iguais à `develop`?** Sim nos 9 casos comparados (saída, código, disco, registro, branch e árvore): mesclada com e sem a branch da atualização, não mesclada, com filtro, filtro e marca, esparsa, arquivo escondido nas duas marcas e escondido com esparsa.

**A recusa deixa o plugin, a branch e os arquivos como estavam?**

| Momento | Plugin | Branch | Arquivos |
|---|---|---|---|
| Antes de trocar o plugin | intacto | intacta | intactos |
| Na branch nova, partindo de uma branch | já voltou, e a mensagem diz | volta à de antes; a criada some | intactos |
| Na branch nova, com o HEAD destacado | já voltou, e a mensagem diz | fica na `develop` (A3) | os da `develop` |

**Cada guarda nova tem teste que cai sem ela?** Sim para as guardas escritas: a cobertura marca como `coberta` cada linha de condição mudada, e o CI do head passou na mutação das 3 specs. A falta do A1 é de uma guarda que não existe, e a mutação não a mostra.

## Vermelho antes do verde
`forge-testes --vermelho 6d5ad1f587a8bd61a0df55a56929cb14d860bcd3 --modulos test_voltar_versao_destino`:

```
vermelho: base=6d5ad1f587a8 head=d5b9136b1439 módulos=test_voltar_versao_destino (restrito por --modulos)
test_a_propria_pasta_forge_fora_do_projeto_recusa · H=ok · B=falha · prova (asserção)
test_arquivo_de_destino_fora_da_forge_recusa_exista_ou_nao · H=ok · B=falha · prova (asserção)
test_atalho_que_fica_dentro_da_forge_volta · H=ok · B=ok · não prova (passa na base)
test_atalho_so_na_develop_recusa_antes_de_copiar · H=ok · B=falha · prova (asserção)
test_atualizacao_nao_mesclada_nao_copia_e_nao_confere · H=ok · B=ok · não prova (passa na base)
test_nome_recusado_sai_escapado · H=ok · B=falha · prova (asserção)
test_o_que_nao_seria_copiado_nao_faz_recusar · H=ok · B=ok · não prova (passa na base)
test_pasta_do_destino_fora_da_forge_recusa_sem_mudar_nada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (asserção)=5
```

Os 3 que passam na base guardam o que não podia mudar.

## Cenários e resultado real
| Cenário | Resultado |
|---|---|
| Quatro módulos da volta de versão, no head | 40 testes, `OK` |
| `forge-mutante --cobertura --base 6d5ad1f587a8bd61a0df55a56929cb14d860bcd3` | linhas de condição mudadas todas `coberta` |
| Mutação | vale o CI do head; não rodada à mão |

As sondas usaram só repositório de brinquedo, com a troca do plugin simulada.
