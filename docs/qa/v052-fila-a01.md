---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fila-a01
commit: 8a940cc2bd38cacd146fdb7493eec81e5989daea
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, item A01 (PR 2103)

Efeito do item: a conferência da entrega pede, no log de mutação, a linha de resultado de cada id das specs da branch.

- ci: 8a940cc2bd38cacd146fdb7493eec81e5989daea verde

CI lido por `gh pr checks 2103`. Pendentes só `pareceres`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo.

afrouxamento real: não. O diff só acrescenta um motivo de recusa; as recusas anteriores continuam no mesmo lugar, e o terceiro campo de `specs_da_branch` tem um só consumidor, ajustado junto.

## Sondas
- S1 · log com as 14 linhas de resultado do CI, spec real do head · espera: aceito · obtido: aceito
- S2 · o mesmo log sem uma das linhas, uma por vez · espera: recusa que nomeia o id e a spec · obtido: 14 de 14 recusados com o id e a spec certos
- S3 · log só com o cabeçalho da rodada · espera: recusa · obtido: recusado, com a lista dos ids (cortada no teto da mensagem)
- S4 · uma linha trocada por sobreviveu, inválido, sem veredito ou controle vermelho · espera: recusa · obtido: as quatro recusadas, com o id
- S5 · log completo com CRLF ou com os resultados em outra ordem · espera: aceito · obtido: aceito
- S6 · linha de resultado antes do cabeçalho da rodada dela · espera: recusa · obtido: recusado, com o id
- S7 · spec dividida em duas, um só cabeçalho, com e sem a linha do segundo arquivo · espera: aceito e recusa · obtido: aceito; recusado com o id e o arquivo
- S8 · id de 32 caracteres, id com hífen e sublinhado, equivalente com e sem testes · espera: aceito · obtido: aceito
- S9 · entrega sem spec no diff, log de outra stack · espera: aceito · obtido: aceito
- S10 · log completo com rc=1 no fim · espera: recusa · obtido: recusado (a última linha não é rc=0)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 registro legítimo de cada forma é aceito | `test_o_log_de_cada_forma_que_a_ferramenta_grava_serve_a_entrega`, `test_cada_id_da_spec_com_a_linha_de_resultado_passa`; S1, S5, S7, S8, S9 | formas de resultado, spec dividida, id de 32 | passou |
| CA-2 sem uma das linhas, recusa com mensagem clara | `test_id_da_spec_sem_a_linha_de_resultado_reprova`, o mesmo teste das formas; S2, S3, S4, S6 | nenhuma linha, uma linha a menos, outra classe | passou |
| CA-3 o id vale só na rodada da própria spec | `test_o_mesmo_id_vale_so_na_rodada_da_sua_spec` | id repetido entre pedidos | passou |
| CA-4 spec fora do formato recusa sem erro | `test_spec_com_mutantes_fora_do_formato_reprova_sem_erro` | sem id, texto, nulo | passou |

Permissões, falha de API e acessibilidade: n/a (conferência local de texto, sem tela).

## Cenários e resultado real

### Testes do item, vermelho antes do verde
`bin/forge-testes --vermelho 5b1c87f5708f5a6fe8e0b1ea6711afa294481c67 --modulos test_meta85_entrega,test_forge_mutante_log_branch`, saída 0, 48 testes verdes no head:

```
vermelho: base=5b1c87f5708f head=8a940cc2bd38 módulos=test_meta85_entrega,test_forge_mutante_log_branch (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-fila-a01.md
tests.test_forge_mutante_log_branch.LogPorBranch.test_o_log_de_cada_forma_que_a_ferramenta_grava_serve_a_entrega · H=ok · B=erro · prova (exceção)
tests.test_meta85_entrega.ProvasDaEntrega.test_id_da_spec_sem_a_linha_de_resultado_reprova · H=ok · B=falha · prova (asserção)
tests.test_meta85_entrega.ProvasDaEntrega.test_o_mesmo_id_vale_so_na_rodada_da_sua_spec · H=ok · B=falha · prova (asserção)
tests.test_meta85_entrega.ProvasDaEntrega.test_spec_com_mutantes_fora_do_formato_reprova_sem_erro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=44; prova (asserção)=3; prova (exceção)=1
```

`test_cada_id_da_spec_com_a_linha_de_resultado_passa` é o controle de aceitação e passa na base, como esperado. A rodada local foi como root; o CI roda sem root.

### Mutação, pelo registro do CI do PR
Check `mutação (specs do diff)`, job 164908986775, sucesso. Nada de mutação foi rodado à mão nesta máquina.

A rodada do CI é de `rev=ff4287f4b640a8742ee8d2e6ada32b6f0f26ce5d` (`refs/pull/2103/merge`), `base=5b1c87f5708f5a6fe8e0b1ea6711afa294481c67`, com `spec=8d0584a351d1181807aaa5090d66e47bf8508fb1445f673c58335075043cd841`, o sha256 de `tests/mutantes/v052-fila-a01.json` no head revisado. Os 14 mutantes, na ordem da spec:

| # | Linha de `bin/forge-check` | O que a guarda sustenta | Resultado |
|---|---|---|---|
| 1 | 4998 | id sem linha de resultado recusa | morreu |
| 2 | 4998 | id com linha de resultado passa | morreu |
| 3 | 4998 | o motivo da falta sai | morreu |
| 4 | 4998 | o resultado vale só para a spec da rodada | morreu |
| 5 | 4996 | o corpo da rodada vai até o cabeçalho seguinte | morreu |
| 6 | 4909 | só morreu ou equivalente servem | morreu |
| 7 | 4909 | o equivalente com testes serve | morreu |
| 8 | 4909 | o equivalente sem testes serve | morreu |
| 9 | 4909 | o id se compara inteiro | morreu |
| 10 | 4909 | a linha de resultado começa pelo id | morreu |
| 11 | 4931 | mutante sem id não derruba a entrega | morreu |
| 12 | 4931 | mutante que não é objeto não derruba a entrega | morreu |
| 13 | 4932 | spec fora do formato recusa | morreu |
| 14 | 4993 | spec sem rodada no head mantém o motivo próprio | morreu |

Cobertura da lista: `bin/forge-mutante --cobertura --base 5b1c87f5708f5a6fe8e0b1ea6711afa294481c67`, saída 0, condições das linhas 4993 e 4998 cobertas. As demais linhas de guarda mudadas (expressão do resultado, corte por rodada e leitura dos ids) têm os mutantes 5 a 13 da tabela. Nenhuma linha de guarda ficou sem mutante.

### Sondas à mão
Feitas em pasta vazia criada para esta etapa, chamando `motivo_da_prova` do head com logs montados; S1 a S4 usam as linhas do registro do CI e a spec real do head. Nenhuma escreveu no pedido nem no repositório.
