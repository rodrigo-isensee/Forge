---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: a774c4fdf17c13c344d3a2e069073b2339a3721c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052 (mutante diz a verdade, PR 1989, E900.993), volta 1

Delta testado: `7c3230e41007..a774c4fdf17c`. No código, muda só como o controle e cada par do mutante de várias trocas rodam com `--base`: agora nos testes do diff e nos inteiros. Os casos que reprovaram voltam a ser recusados e a guarda sem mutante está coberta. Sem defeito novo.

afrouxamento real: nenhum. Contra a develop (`2f3d3289`), o head roda os mesmos conjuntos que ela rodava e mais os inteiros; nas sondas, onde o código de saída difere, o head recusa o que a develop aceitava com `--base` e já recusava na spec inteira. Mutante de uma troca só segue com um conjunto de testes, como na develop.

- ci: a774c4fdf17c13c344d3a2e069073b2339a3721c verde

Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Suíte e mutação são as do CI: os `mutação (specs do diff)` passaram, inclusive os das duas specs `v052-mutante-diz-a-verdade`. A mutação não foi rodada localmente, por carga.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| morte só com os mesmos testes verdes sem a troca | CT-10 | teste que depende de outro que o corte tira | passou |
| par que morre sozinho é recusado | CT-11 | morre só nos testes do diff, ou só nos inteiros | passou |
| guarda dos pares com mutante (achado da volta anterior) | CT-12 | conjunto do par | passou |
| spec honesta igual à develop, com e sem `--base` | CT-13 | equivalente, várias trocas, dois processos | passou |
| controle extra na mesma cópia não afrouxa | CT-14 | resíduo de teste na cópia | passou |
| um mutante por linha de guarda mudada | CT-09 | n/a | passou |

CT-01 a CT-08 da rodada anterior não mudam de resultado: o delta não toca sinal, log de prova nem leitura de condição.

## Cenários e resultado real
Repositórios descartáveis, specs de brinquedo; ferramenta da develop, do head anterior (`7c3230e4`) e do head.

- CT-10, duas trocas sem efeito, testes do diff vermelhos sem os de fora (duas variantes): develop 2 `controle vermelho`, head anterior 0 `morreu`, head 2 `controle vermelho`.
- CT-11, par que morre sozinho só nos testes do diff: develop 2 `inválido`, head anterior 0 `morreu`, head 2 `inválido`.
- CT-12, em cópia da ferramenta, a linha dos conjuntos do par voltada para um só: só os inteiros dá 0 `morreu` onde o head dá 2; só os do diff, idem. O `--conferir --base` sai 0 e as linhas de guarda do delta têm mutante nas duas specs; a `--cobertura --base` sai 0 (só vê condição).
- CT-13, com e sem `--base`, código igual ao da develop: troca que morre, que sobrevive e morta só por teste de fora; equivalente verdadeiro; duas trocas que só juntas morrem; duas que sobrevivem; testes só do diff; dois mutantes com `--processos 2`. Sem sobra de pasta.
- CT-13, onde difere (só com `--base`): par que um teste de fora mata sozinho e controle vermelho em teste de fora saem 0 na develop e 2 no head, o mesmo 2 que a spec inteira dá na develop.
- CT-14, teste de fora que deixa arquivo na cópia e teste do diff sensível a ele, também apagando o arquivo ao falhar: com `--base`, develop 1, head 2. Nenhuma variante terminou em 0.

## Vermelho antes do verde
Contra o head reprovado, `bin/forge-testes --vermelho 7c3230e41007182ffc474f9cc80f0faec60a5200 --modulos test_mutante_diz_a_verdade`:

```
vermelho: base=7c3230e41007 head=a774c4fdf17c módulos=test_mutante_diz_a_verdade (restrito por --modulos)
CorteDosTestes.test_par_que_morre_sozinho_so_nos_testes_do_diff_e_invalido · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_varias_trocas_com_teste_do_diff_vermelho_sem_os_de_fora_e_controle_vermelho · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_sem_corte_os_testes_rodam_uma_vez_so · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=18; prova (API ausente)=1; prova (asserção)=2
```

Nenhum caiu no head. Os demais guardam comportamento que o head anterior já tinha. Rodada local como root; o CI roda sem.

## Limites
- Os dois conjuntos rodam na mesma cópia do mutante; um teste que grava estado nela pode mudar o resultado seguinte. A develop já reusa a cópia entre controle e mutante, então isso não dá caminho novo a quem escreve os testes.
- Sinal durante a limpeza final, ou um segundo sinal em seguida, pode deixar a pasta temporária: anterior a esta entrega, sem mudança no delta.
