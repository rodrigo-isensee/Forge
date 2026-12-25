---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-suite-diz-o-que-travou
commit: e3bd0123b2f99287a8f02c464d595d4417243848
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-25
---
# QA: v052 E900.234 (PR 1763), revalidação

- ci: e3bd0123b2f99287a8f02c464d595d4417243848 verde

Aprovado. O órfão morto some, o método travado aparece mesmo com saída longa, a parte do Diário tem prazo próprio e filho com falha segue reprovando. A1 e A2 do parecer anterior estão resolvidos. A3 e A4 seguem abertos por decisão do pedido (corpo do PR e ideia SUITE-PRAZO-NA-DESCOBERTA). A5 é novo. Delta conferido: `4e0a93343340f6c5926e1524d44409654d118583..e3bd0123b`.

Afrouxamento real: não. Na comparação com a develop entra um limite que só reprova, e a colheita só alcança processo que não é filho lançado pela parte. O prazo do Diário sobe de 12 para 17 min dentro deste PR; a develop não tem prazo nenhum, e o corte do job (20 min) continua.

## Achados

- A3 (recomendado) scripts/suite-partes.py:512 · O prazo não cobre a descoberta no processo pai: módulo de teste que trava no import deixa a parte presa até o corte do job, sem nome.
- A4 (recomendado) scripts/suite-partes.py:462 · No resumo do passo, o estouro sai como `falhou sem teste identificado` e `FAILED (prazo)`; a unidade em curso não chega ao resumo.
- A5 (recomendado) scripts/suite-partes.py:169 · Preso em `setUpClass` ou `setUpModule`, a frase manda rodar `esse teste`: no primeiro caso nomeia o teste anterior, já terminado; no segundo, sem teste iniciado, não há nome.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste preso: parte vermelha, unidade nomeada | `PrazoDaParte`, filho preso; sonda `preso` | prazo esgotado | passou |
| Método travado na tela e o que fazer | teste da saída longa; sondas `falador` e `preso` | registro acima de 4000 bytes; trava fora de um teste | passou no método; falha fora dele (A5) |
| Órfão morto some, sem tomar o código dos filhos | testes do órfão e do código de saída; sonda `orfao` | filho lançado já morto | passou |
| Parte sã do Diário segue verde | teste do prazo do Diário; sonda `diario` | acima do prazo comum, abaixo do do Diário | passou |
| O prazo de cada fluxo cabe no job | teste dos três workflows | corte do job menos 3 min | passou |
| Filho com falha reprova a parte | sondas `falha` | saída 1, `_exit(3)`, sinal 9, sem relatório | passou |
| Nome na anotação só no alfabeto seguro | teste do texto do prazo | nome inseguro | passou |
| Cada guarda nova com mutante | as três specs em `tests/mutantes/` | n/a | passou |

## Sondas e resultado real
Repositório de brinquedo no rascunho, com os prazos encolhidos só nelas. Nenhum processo das sondas ficou vivo.

- **`orfao` (prazo de 600 s, sob Actions):** script da develop, código 0; script do parecer anterior, código 1; script deste head, código 0.
- **`falador` (5000 bytes antes de travar, prazo de 10 s):** o anterior dá só `em curso: test_a há 10 s`; este acrescenta `(último teste iniciado: test_a.T.test_a). Rode esse teste sozinho para ver onde ele espera.`
- **`preso`:** código 1 em 10,6 s, `FAILED (prazo)`, com a mesma frase.
- **`diario` (prazo comum de 4 s, Diário de 30 s, unidade de 8 s):** `GITHUB_WORKFLOW=Diário`, `OK`; `CI` ou sem a variável, `FAILED (prazo)`. Diário com 8 s e unidade de 60 s: vermelho. Sem encolher, `prazo_da_parte` dá 1020 s para `Diário` e 720 s para os outros.
- **`falha`:** asserção, `_exit(3)` e sinal 9 com o irmão ainda rodando, `_exit(0)` sem relatório e órfão morto seguido de falha saem todos com código 1 e a causa certa na anotação.
- **`setUpClass` e `setUpModule` presos:** vermelho com a unidade certa; a frase sai como descrito em A5.
- **Folga do Diário:** nas rodadas de `diario.yml` lidas pela API, os passos antes da suíte levaram de 10 a 33 s, e a maior parte sã vista, 911 s. Os 1020 s cabem no job de 1200 s.

## Testes, vermelho e mutantes
- `python3 -m unittest tests.test_suite_partes` (Python 3.14.4): 73 testes, OK.
- `bin/forge-testes --vermelho 04c7de42fc4922d8f75915a313741676e7c9b227 --modulos test_suite_partes` (head da cópia: o de código mais um commit de parecer; o cabeçalho ficou fora do trecho capturado):

```
tests.test_suite_partes.PrazoDaParte.test_colher_orfaos_nao_toma_o_codigo_de_saida_do_filho_lancado · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_o_diario_tem_prazo_proprio · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_o_metodo_travado_sai_na_anotacao_mesmo_com_saida_longa · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_o_orfao_morto_e_colhido_durante_a_parte · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_o_prazo_cabe_no_job_e_o_texto_so_leva_nome_seguro · H=ok · B=erro · prova (exceção)
tests.test_suite_partes.PrazoDaParte.test_o_prazo_de_cada_fluxo_que_chama_a_parte_cabe_no_job · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=67; prova (API ausente)=1; prova (asserção)=4; prova (exceção)=1
```

- Mutantes: as guardas novas do delta têm mutante na spec `-3` (prazo por fluxo, valor do Diário, chamada da colheita, exclusão dos filhos lançados, espiada sem colher, ausência de filho, registro inteiro, nome seguro). O `AttributeError` da colheita só existe fora do Linux e não tem mutante. `bin/forge-mutante --cobertura --base 6f4aec9951e982d312a8a2ec26bcead26eb21f50` marca como `coberta` toda linha de condição que lista. A rodada foi lida no CI: os três jobs `mutação (specs do diff)` concluíram com sucesso no head.

## CI
Check-runs do head de código: suíte nas 10 partes, teto de pulados, python 3.14, verificações longas, instalação, mutação e catraca concluídos com sucesso.

## Não cumprido
`forge-check pr --previo`: não cumprido, por ordem.
