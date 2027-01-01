---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-escritor
commit: 1f7cb712822c8290e9ee82205c3e957e512c24a1
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, mover e trazer de volta as provas antigas (E900.1642, PR 2078)

## Rodada 1 (head 3bac7062, reprovado)
**Reprovado**, por um bloqueante (A1): mover e trazer de volta não devolve o registro que havia. Nenhuma linha se perde, mas a ordem muda para sempre, e há leitor que passa a responder outra coisa. O resto do que o item pede passou.

### Achados da rodada 1
- A1 (bloqueante) bin/forge_check_provas.py:277 · mover e voltar não restaura o registro: as provas voltam juntas e as outras linhas mudam de lugar (1644 de 4664 no registro do v052 em cópia). Com `conferida` solta entre elas, o início da entrega muda e segue mudado. Mesma raiz do A1 do review.
- A2 (recomendado) bin/forge_check_provas.py:259 · depois do `--voltar`, mover com outro `--ate` é recusado até repetir, na ordem, cada `--ate` já usado. A mensagem manda repetir o que está escrito na parte, e não diz que há sequência quando houve mais de uma.

### Sondas da rodada 1
- S1 · selo, `E1 conferida <c1>`, `entrega conferida <c2>`; `--provas`, depois `--voltar` · espera: última base em c2 nos três momentos · obtido: c2 antes, c1 movido, c1 depois do `--voltar`, rc 0
- S2 · cópia do registro do v052, `--provas --ate '2026-12-29 11:00'`, `--voltar` · espera: o registro de antes · obtido: mesmas linhas, 1644 de 4664 em outra posição
- S3 · a mesma cópia: mover, voltar, mover, voltar · espera: a 2.ª volta igual à 1.ª · obtido: igual byte a byte nos dois sentidos
- S4 · mover com `--ate` 28/12, `--voltar`, mover com `--ate` 29/12 · espera: move · obtido: recusa; passa depois de repetir o de 28/12

### Critérios na rodada 1
CA-1 (mover, voltar e repetir dá o mesmo registro) falhou pela ordem das linhas e pela base; CA-2 a CA-6 passaram. Cenários CT-01 a CT-06 em cópias: `--ate` de 3 dias, erro de disco em cada `fsync` e troca de nome, leitores iguais. Vermelho contra a develop 7835ebbd: 24 testes provam. CI verde no head 3bac7062.

## Rodada 2 (head 1f7cb712, aprovado)
**Aprovado.** Conferido só o delta `3bac7062..1f7cb712`. Os dois achados estão fechados e não há bloqueante novo. Resta um recomendado (A3).

- **A1, fechado.** A troca que mudaria a lista de bases é recusada antes de gravar, sem parte solta (S5). Nos registros copiados do v052 e do v049, as bases ficam iguais movido e devolvido. A posição das linhas não volta: pelo critério do corte 3 (mesma sequência de provas, mesmo conjunto de linhas, mesmas bases), isso é aceito, e o corpo do PR, o `--help` e o fragmento do changelog dizem.
- **A2, fechado.** A recusa manda repetir, na ordem, o `--ate` de cada parte solta, e o teste `test_outro_ate_depois_do_voltar_diz_a_sequencia_a_repetir` confirma que funciona.

afrouxamento real: sim, o do PR (a prova passa a poder sair do pedido, só pela ferramenta), coberto pela decisão do dono de 29/12 18:00. O delta não enfraquece controle nenhum: recusa mais (bases, link físico, mais formas de decisão do dono) e não toca `hooks/`.

- ci: 1f7cb712822c8290e9ee82205c3e957e512c24a1 verde

## Achados
- A3 (recomendado) bin/forge_check_provas.py:281 · a recusa manda "mova antes até ela", mas se a prova anterior à `conferida` solta tem data igual ou posterior à da entrega seguinte, não há `--ate` que faça isso: a menor diz "nenhuma prova". Nada muda no pedido; os registros do v052 e do v049 não caem no caso.

## Sondas
- S5 · a entrada da S1 · espera: recusa sem mudar nada, ou mover sem trocar a base · obtido: recusa com a causa, pedido igual, nenhum arquivo novo; `--ate` 02/01 06:59 e depois 03/01 movem, e `--voltar` mantém as bases e as linhas
- S6 · cópia do registro do v052, maior `--ate` aceito · espera: move e volta com as mesmas bases · obtido: 1 chamada, 1.004.688 para 807.338 bytes; `--voltar` igual em bases, conjunto e sequência; 1723 de 4733 linhas em outra posição
- S7 · cópia do registro do v049, o mesmo · espera: o mesmo volume de antes do delta · obtido: 2 chamadas (a 1.ª no teto da parte), 1.402.496 para 409.260 bytes, igual com o código de 3bac7062 e o de 1f7cb712; `--voltar` mantém bases
- S8 · selo de 05/01, `E1 conferida`, `entrega conferida` de 02/01; todo `--ate` · espera: algum passo move o selo, como diz a mensagem · obtido: abaixo de 05/01 10:00, "nenhuma prova"; de 05/01 10:00 em diante, recusa de base

## Critério → teste → resultado
| Critério (E900.1642) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 mover e voltar: mesma sequência de provas, mesmo conjunto de linhas, mesmas bases | `test_bases_da_conferencia_mudariam_recusa`, `test_bases_trocadas_por_quem_montou_o_texto_recusa_nos_dois_sentidos`, S5 a S7 | `conferida` e base do dono entre as provas | passou |
| CA-2 `--ate` a menos de 3 dias é recusado | `tests/test_arquivar_historico.py` | 3 dias | passou |
| CA-3 sem `--provas` e `--voltar`, faz o de hoje | `tests/test_arquivar_historico.py` | n/a | passou |
| CA-4 depois de mover, os leitores acham as provas | `tests/test_provas_arquivadas.py` | leitores | passou |
| CA-5 falha no meio deixa tudo como estava | `test_falha_em_cada_passo_deixa_o_pedido_igual`, `test_temporario_com_outro_nome_recusa` | cada `fsync` e troca de nome; link físico | passou |
| CA-6 afrouxamento coberto; decisão do dono fica no pedido | `test_decisao_em_forma_que_so_um_leitor_aceita_nao_sai`, `test_prova_que_so_cita_a_frase_ou_abre_pergunta_sai` | formas que só um leitor aceita | passou |

## Testes locais
`python3 -B -m unittest tests/test_arquivar_historico.py tests/test_provas_arquivadas.py`: `Ran 79 tests in 163.904s`, `OK`. Suíte inteira: a do CI no head.

## Vermelho antes do verde
`bin/forge-testes --vermelho 3bac7062917f8d1f1f4e1d94c260d732c38e5b41 --modulos test_arquivar_historico` (sem as linhas `não prova`), rodado sobre o head mais o commit do parecer antigo, por isso ele aparece entre os revertidos:

```
vermelho: base=3bac7062917f head=00a896fd9c3f módulos=test_arquivar_historico (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_check_provas.py, changelog.d/v052-arquivar-provas-escritor.md, docs/qa/v052-arquivar-provas-escritor.md
mantidos no HEAD: tests/mutantes/v052-arquivar-provas-escritor-4.json, tests/mutantes/v052-arquivar-provas-escritor.json, tests/test_arquivar_historico.py
tests.test_arquivar_historico.ArquivarProvas.test_bases_da_conferencia_mudariam_recusa · H=ok · B=falha · prova (asserção)
tests.test_arquivar_historico.ArquivarProvas.test_bases_trocadas_por_quem_montou_o_texto_recusa_nos_dois_sentidos · H=ok · B=falha · prova (asserção)
tests.test_arquivar_historico.ArquivarProvas.test_decisao_em_forma_que_so_um_leitor_aceita_nao_sai · H=ok · B=falha · prova (asserção)
tests.test_arquivar_historico.ArquivarProvas.test_outro_ate_depois_do_voltar_diz_a_sequencia_a_repetir · H=ok · B=falha · prova (asserção)
tests.test_arquivar_historico.ArquivarProvas.test_parte_solta_e_diferente_recusa_e_nao_muda · H=ok · B=falha · prova (asserção)
tests.test_arquivar_historico.ArquivarProvas.test_temporario_com_outro_nome_recusa · H=ok · B=falha · prova (asserção)
rc=0
```

## Mutantes
A mutação das quatro specs do diff está verde no CI do head; não a rodei de novo. `bin/forge-mutante --cobertura --base 3bac7062917f8d1f1f4e1d94c260d732c38e5b41`: as 5 linhas de condição mudadas saem `coberta`, e a condição com `or`/`and` das decisões e do temporário tem mutante por operando.

## Fora do diff
Depois do `--voltar`, o aviso de histórico fora de ordem ganha 1 linha no v052 e 2 no v049; é aviso, sem reprova, e decorre da posição não prometida.

## Limites
- Todo ensaio em cópia no scratchpad, com a busca nas raízes de brief desligada; nenhum registro de verdade foi movido.
- Queda de energia não foi testada: só erro na chamada de gravação.
- Sem telas: acessibilidade não se aplica.
