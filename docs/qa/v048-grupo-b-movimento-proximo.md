---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: af72ae81dae6c9fe02db5098ba3d3d69efc13f41
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: grupo B (M2-MOVER-VARIOS, MOVIMENTO-ID-REPETIDO, O4-PROXIMO-SO-DO-DONO), E14.1403

- ci: af72ae81dae6c9fe02db5098ba3d3d69efc13f41 verde (`gh pr checks`: suíte 1 a 10, passos, python 3.14, pareceres, verificações longas, instalação, teto de pulados, árvore provada; só a `catraca` espera o rótulo do dono, como o brief previa). O head atual do PR (7490b6e3) só soma o parecer de segurança; o CI dele ainda rodava.

## Achados
- A1 (recomendado) bin/forge-check:9359 · `CLASSE_DO_DONO` é procurada em todas as células do cartão, não só na Obs; um título com `dono: main` já mandaria o cartão ao dono. Restringir à coluna Obs.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| M2-MOVER-VARIOS: vários cartões, falha fechada | `MovimentoVarios` (movem_todos, inexistente_entre_varios, novos_com_de_traco, bloqueado_sem_entrada, vazio, repetido_na_chamada, titulo) | cartão ausente, vazio, repetido, `--titulo` | passou |
| M2: um cartão só segue como antes | `test_um_cartao_inexistente_sozinho_segue_como_antes` | caminho de 1 cartão | passou |
| MOVIMENTO-ID-REPETIDO: recusa sem fundir | `test_id_em_duas_secoes_recusa_sem_fundir`, `test_id_repetido_em_um_dos_varios_recusa_todos`, `test_cartao_em_duas_secoes_recusa_sem_fundir` | ID em 2 seções, caixa diferente | passou |
| O4: só `dono: main/custo/trava/escopo` vai ao dono | `ProximoSoDoDono` (cada classe, fora do vocabulário, outro pedido, misto, Bloqueado e Sem credencial) | `custos`, `main-extra`, `pre-dono` | passou |
| O4: reprovação repetida só vai ao dono se a classe é dele | `test_classe_do_dono_reprovada_n_vezes...`, `test_a_mesma_classe_reprovada_n_vezes...jarvis` | limiar | passou |
| Custo dos hooks +553 (+0,008%, teto +0,5%) | `MEDIDA_DO_CORPUS` e `tests/provas/v0479-corpus-custo.md` | teto do dono | passou (CI) |

## Cenários e resultado real
- Troca dos testes existentes, conferida sem afrouxar: (1) `test_cartao_em_duas_secoes_sai_das_duas` virou recusa (rc 1, quadro e histórico intactos) e o comportamento antigo seguiu coberto na função sem IO (`test_linha_movida_tira_o_cartao_repetido...`); (2) `test_so_leitura_e_bloqueio_do_quadro` ganhou `dono: trava` na Obs, necessário pela regra nova, e a asserção do bloqueio ficou; (3) o teste do limiar ao dono foi dividido em classe do dono (`consentimento`, ao dono) e classe comum (jarvis), sem perder o caso. Nenhuma asserção removida.
- Vermelho antes do verde: `bin/forge-testes --vermelho 268766eab20bcc40f606f98967895ffbf6daabd9 --modulos test_proximo,test_sobreposicao_quadro,test_acao_da_reprovacao`, saída 0: `contagem: não prova (passa na base)=111; prova (asserção)=16`; entre os que provam, `MovimentoVarios.test_varios_cartoes_numa_chamada_movem_todos` e `test_varios_cartoes_novos_com_de_traco_nascem` (B=falha, H=ok).
- Mutantes, uma rodada por pedido (as specs são de pedidos diferentes): `bin/forge-mutante tests/mutantes/v048-movimento-varios.json tests/mutantes/v048-movimento-varios-2.json --processos 4`: M1 a M12 `morreu`. `bin/forge-mutante tests/mutantes/v048-proximo-so-do-dono.json tests/mutantes/v048-proximo-so-do-dono-2.json --processos 4`: O4-M1 a O4-M11 `morreu`. Nenhum sobrevivente.
- Cobertura de mutantes: `bin/forge-mutante --cobertura --base 268766ea...` não lista condição sem mutante (só `coberta` e `isenta` justificada); as 5 specs antigas editadas só realinham ao movimento de vários cartões.
- Limites: sem teste de acessibilidade ou E2E (não há interface); `historico.md` como link simbólico segue recusado (código intacto).
