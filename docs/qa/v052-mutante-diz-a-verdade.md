---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: a48734ea36701bcdc6b3b23b6a9fb745cf06aa34
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052 (mutante diz a verdade, PR 1989, E900.1023), revalidação

Delta testado: `a774c4fdf17c..a48734ea3670`. No código, muda como o `--base` confere o equivalente declarado e o mutante de várias trocas: a rodada volta a ser a da develop e, só depois do aceite, há uma conferência em cópia limpa que apenas recusa. Sem defeito novo.

afrouxamento real: não. Contra a develop (`2f3d3289`), nenhum caso válido das sondas sai com código menor no head, com `--base` ou na spec inteira; a conferência nova só troca um aceite por recusa.

- ci: a48734ea36701bcdc6b3b23b6a9fb745cf06aa34 verde

Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Suíte e mutação são as do CI: os `mutação (specs do diff)` passaram, inclusive os das duas specs `v052-mutante-diz-a-verdade`. A mutação não foi rodada localmente, por carga.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| nenhum aceite com `--base` que a develop recusava | CT-15 | código de saída, develop x head | passou |
| casos legítimos seguem saindo 0 | CT-16 | equivalente, várias trocas, uma troca, listas iguais | passou |
| teste do diff vermelho no controle é recusado | CT-17 | equivalente e várias trocas | passou |
| arquivo deixado por um teste | CT-18 | resíduo na cópia | passou |
| teste que muda de resultado conforme a vez | CT-19 | contador dentro e fora da cópia | passou |
| tempo num caso cortado e num comum | CT-20 | n/a | medido |
| um mutante por linha de guarda mudada | CT-21 | n/a | passou |

CT-01 a CT-09 não mudam de resultado. CT-10, CT-11 e CT-13 seguem recusando ou aceitando como antes. CT-14 volta ao resultado da develop (1, `sobreviveu`; o head anterior dava 2). CT-12 mirava uma linha que saiu.

## Cenários e resultado real
Repositórios descartáveis, specs de brinquedo; ferramenta da develop, do head anterior (`a774c4fdf`) e do head, 63 casos, com `--base` e na spec inteira.

- CT-15: na spec inteira, head igual à develop. Com `--base`, o head só difere para mais: par que só morre em cópia limpa, teste de fora vermelho e equivalente que o teste de fora mata saem 2 no head (0 na develop); teste com contador fora da cópia também pode passar de 0 para 2.
- CT-16: equivalente verdadeiro (uma e duas trocas), duas trocas que só juntas morrem, troca que morre e listas iguais saem 0 nos três; troca que sobrevive sai 1.
- CT-17: duas trocas sem efeito, equivalente e uma troca com teste do diff vermelho sem os de fora: develop 2 e head 2, `controle vermelho`. O head anterior saía 0 no equivalente.
- CT-18: arquivo deixado que salvava o par: head 2, como a develop (o anterior saía 0). Arquivo que derruba o controle ou o par na cópia usada: mesmo código da develop. Sem sobra em `$TMPDIR`.
- CT-19: nenhum aceite que a develop recusava. O contador fora da cópia é zerado antes de cada rodada.
- CT-20, mediana de 5 rodadas com `--base`, máquina carregada (load de 12 a 21 em 4 CPUs): comum de uma troca, 2,11 s na develop e 1,91 s no head; cortado de várias trocas, 1,75 s e 3,82 s (anterior 2,88 s); cortado equivalente, 1,00 s e 2,17 s; três mutantes juntos, 4,34 s e 8,59 s (`--processos 4`: 3,54 s e 6,10 s). O custo extra é só do aceito com testes cortados.
- CT-21: `--conferir --base` sai 0. `--cobertura --base 2f3d3289` sem linha `sem mutante` nem `apagada`. Contra `a774c4fdf` sai 1 só por `apagada · estado != 'ok'`: é a saída do laço removido; a condição que ficou tem mutante.

## Vermelho antes do verde
`bin/forge-testes --vermelho a774c4fdf17c13c344d3a2e069073b2339a3721c --modulos test_mutante_diz_a_verdade`, 30 testes, nenhum caiu no head:

```
vermelho: base=a774c4fdf17c head=a48734ea3670 módulos=test_mutante_diz_a_verdade (restrito por --modulos)
CorteDosTestes.test_arquivo_deixado_pelo_teste_de_fora_nao_salva_o_par_que_morre_nos_do_diff · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_equivalente_que_so_os_testes_do_diff_desmentem_e_recusado · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_equivalente_que_um_teste_fora_do_diff_mata_e_invalido · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_o_sobrevivente_segue_sobrevivente_com_o_teste_de_fora_vermelho · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_par_que_cai_na_copia_usada_segue_recusado · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_par_que_so_os_testes_do_diff_matam_na_copia_limpa_e_invalido · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_par_que_so_sobrevive_com_o_arquivo_da_rodada_anterior_e_invalido · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_par_que_um_teste_fora_do_diff_mata_sozinho_e_invalido · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_so_o_equivalente_e_o_de_varias_trocas_cortados_levam_os_testes_inteiros · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_teste_de_fora_que_nao_prova_recusa_o_mutante_de_varias_trocas · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_troca_que_so_existe_na_copia_que_o_teste_mudou_e_invalida · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=19; prova (asserção)=11
```

Rodada local como root; o CI roda sem.

## Limites
- Com `--base`, um teste cujo resultado depende de estado deixado por execução anterior pode dar resultado diferente do da spec inteira, como já ocorre na develop.
- Sinal durante a limpeza final, ou um segundo sinal em seguida, pode deixar a pasta temporária: anterior a esta entrega, sem mudança no delta.
