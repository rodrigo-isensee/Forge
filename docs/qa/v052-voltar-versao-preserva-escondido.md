---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-preserva-escondido
commit: a643141a5d078ee8092333ad247e98bc903fdae3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-26
---
# QA: v052, volta de versão preserva o arquivo escondido (E900.451, PR 1810)

**Veredito:** aprovado, com três recomendações. **Afrouxamento real: não.** Em relação à `develop`, a volta grava em menos arquivos e ganhou uma parada (marcas que não se leem). Nenhuma asserção ou guarda saiu. A spec de mutação antiga mudou o teste citado num item e a linha citada em outro, e as três specs passaram no CI.

- ci: a643141a5d078ee8092333ad247e98bc903fdae3 verde

Check-runs do head de código: as 10 partes da suíte, a instalação, a catraca, o teto de pulados e a mutação das 3 specs do diff com `success`.

## Achados
- A1 (recomendado) bin/forge-voltar-versao:122 · na falha de leitura das marcas o plugin já voltou, e o "rode de novo" roda a versão antiga, sem esta proteção, que copia por cima do escondido. Trocar o conselho por pedir ajuda ao Jarvis.
- A2 (recomendado) bin/forge-voltar-versao:158 · com arquivo mantido, a mensagem final diz que os arquivos de antes voltaram: não repete que o registro os deixa de fora nem onde está a cópia de antes, e o ponto sai marcado como usado.
- A3 (recomendado) bin/forge-voltar-versao:103 · já existia: atualização não mesclada com arquivo marcado e mudado recusa a troca com o motivo vazio, sem nomear o arquivo. O conteúdo fica intacto, na base e no head.

## Critério → teste → resultado
| Critério (E900.437) | Teste (`tests/test_voltar_versao_escondido.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Marcado com mudança fica como está e é nomeado | `test_marcado_com_mudanca_fica_byte_a_byte_e_e_listado` | as duas marcas | passou |
| Marcado sem mudança, ausente ou igual pelos filtros volta | `test_marcado_sem_mudanca_volta`, `test_marcado_fora_do_cone_volta`, `test_fim_de_linha_que_o_git_iguala_nao_conta_como_mudanca`, `test_bytes_iguais_aos_do_indice_nao_contam_como_mudanca` | ausente, fim de linha | passou |
| Atalho no lugar do marcado | os três testes `test_atalho_*` | tipo do arquivo | passou |
| Nome com caractere de controle | `test_nome_com_controle_sai_escapado` | caractere especial | passou |
| Só o escondido a voltar | `test_so_o_escondido_a_voltar_nao_diz_que_esta_como_antes` | nada a registrar | passou |
| Marcas que não se leem | `test_marcas_que_nao_se_leem_nao_copiam_nada` | erro do git | passou |

## Respostas do brief
**A pessoa entende o que ficou de fora e o que fazer?** Em boa parte. O aviso nomeia cada arquivo e separa dois casos: a mudança ainda vale (não fazer nada) ou quer a versão de antes, ou está em dúvida (guardar cópia e pedir ajuda). O que falta está em A2.

**A volta sem arquivo escondido segue igual, com e sem cópia esparsa?** Sim. Nos dois casos, base e head deram a mesma saída, o mesmo disco, o mesmo registro e a árvore limpa.

**O que fica pela metade quando um arquivo é mantido?**

| Onde | Como fica |
|---|---|
| Disco | o arquivo mantido guarda o conteúdo da pessoa; os demais voltam |
| Registro na branch `forge/voltar-*` | os demais; o mantido segue como na `develop` |
| Plugin | volta por inteiro, ainda que o arquivo mantido seja o `.forge/versao` |
| Ponto de retorno | marcado como usado; repetir o comando não oferece a cópia de novo |

Com dois mantidos, sendo um deles o `.forge/versao`, o registro levou só o arquivo que a atualização tinha apagado, e o arquivo de versão seguiu o da pessoa.

## Cenários e resultado real
| Cenário | Resultado |
|---|---|
| Testes da volta escondida e da volta esparsa, no head | 29 testes, `OK` |
| Base contra head, sem escondido, sem esparsa e com esparsa | iguais |
| Um arquivo mantido; dois mantidos | tabela acima; saída 0 |
| Marcas que não se leem, com o HEAD destacado | saída 1, nada copiado; a branch `forge/voltar-*` fica, porque o retorno ao HEAD destacado não acontece. Borda de falha dupla, sem perda de conteúdo |
| Atualização não mesclada, arquivo marcado e mudado, nas duas marcas | recusa a troca e preserva o conteúdo (A3) |
| Nome que não é UTF-8 | o programa cai antes da cópia, na base e no head; o corpo do PR o declara não testado |

As sondas usaram só repositório de brinquedo, com a troca do plugin simulada.

## Vermelho antes do verde
Saída do `forge-testes --vermelho fa77f4ce556b --modulos test_voltar_versao_escondido` (o head citado só acrescenta pareceres ao head de código):

```
vermelho: base=fa77f4ce556b head=f6e5ccd28968 módulos=test_voltar_versao_escondido (restrito por --modulos)
test_atalho_no_lugar_do_marcado_nao_e_atravessado · H=ok · B=falha · prova (asserção)
test_atalho_para_o_caminho_escrito_no_indice_tambem_e_mudanca · H=ok · B=falha · prova (asserção)
test_marcado_com_mudanca_fica_byte_a_byte_e_e_listado · H=ok · B=falha · prova (asserção)
test_marcas_que_nao_se_leem_nao_copiam_nada · H=ok · B=falha · prova (asserção)
test_nome_com_controle_sai_escapado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=6; prova (asserção)=5
```

Os 6 que passam na base guardam o que não podia mudar.

## Mutação
- `forge-mutante --cobertura --base fa77f4ce556b`: todas as linhas de condição mudadas saíram como `coberta`; nenhuma ficou sem mutante declarado.
- Rodada local das duas specs: não executada. Saída: `o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado`. Vale o check de mutação do CI no head de código, com as 3 specs em `success`.
