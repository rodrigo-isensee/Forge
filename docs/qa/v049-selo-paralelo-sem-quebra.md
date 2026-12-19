---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: 0ecd1b596ef287fcb62844a8d7a91a064d5a5afc
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 selo em paralelo sem quebra (E1.2802)

- ci: 0ecd1b596ef287fcb62844a8d7a91a064d5a5afc verde

Primeira rodada, diff inteiro do head 0ecd1b59 contra a develop (base 1e30b979): `bin/forge-check` (`completar_fora`, `pedido_travado`, `SeloRecusado`, `ultimo_selo`, leitura do selo sob trava, ids só com dígito ASCII), `bin/forge-testes`, `tests/test_selo_paralelo.py` (31 testes), cinco specs de mutantes, medida do corpus. Os commits seguintes (review 19751a22 e segurança f1d6dfad) só trazem pareceres.

afrouxamento real: sim. O selo passa a completar o Fora com etapa de outro papel acrescentada ao pedido depois do `brief gerar`, o que antes reprovava por corte (M16 de `R-BRIEF`). Está coberto pela decisão do dono de 16/12 10:17 (opção D, requisitos R1 a R6) e o PR leva o rótulo `afrouxa-regra`. O afrouxamento é estreito: nunca entra etapa do papel do destino, só id ausente do brief inteiro, só com o título do Fora gerado, só acrescentando linhas, com teto; item novo de `## Escopo`, etapa do destino e etapa arquivada seguem como hoje.

## Critério → teste → resultado
Os critérios são os ataques A0 a A12 e os fluxos L1 a L7 do modelo de ameaças (`docs/security/ameacas/v049-selo-paralelo-sem-quebra.md`), que o pedido fixou como requisito (R1 a R6 da decisão do dono).

| Critério | Teste (`tests/test_selo_paralelo.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| A0 item de escopo novo, arquivada e junta-delegações seguem reprovando | `test_item_novo_de_escopo_continua_reprovando`, `test_arquivada_nao_completa`, `test_junta_delegacoes_continua` | etapa viva vs `Escopo` vs arquivo | passou |
| A1 (R1) etapa nova do papel do destino não é completada | `test_etapa_nova_do_destino_continua_reprovando` | papel do destino | passou |
| A2 (R2) id citado em qualquer seção não é completado | `test_id_citado_fora_do_entregar_nao_completa` (6 seções: cabeçalho, objetivo, ler, decisões, aspas, PQ) | id dentro do brief inteiro | passou |
| A3 (R3) só acrescenta; título parecido não completa | `test_completar_so_acrescenta`, `test_titulo_parecido_nao_completa` (5 títulos) | título exato; prefixo do texto antigo | passou |
| A4 (R4) fora do `brief_vencido` | `test_brief_vencido_nao_muda_com_etapa_nova` | hook só lê | passou |
| A5 (R5) dígito Unicode fora | `test_id_com_digito_unicode_nao_completa` | `E1.٣` | passou |
| A6 (R6) teto de ids e de bytes | `test_completar_respeita_teto`, `test_selo_acima_do_teto_reprova_sem_regravar` | teto e teto+1 | passou |
| A7 brief trocado depois do selo barra | `test_brief_mudado_depois_do_selo_barra`, `test_conteudo_de_outro_brief_selado_barra` | sha de agora | passou |
| A8 só o último selo do nome vale | `test_selo_antigo_do_mesmo_nome_barra` | selo antigo | passou |
| A9 brief mudado durante o selo não sela | `test_brief_mudado_durante_o_selo_nao_sela`, `test_dois_selos_do_mesmo_brief_um_so_grava` | releitura sob a trava | passou |
| A10 etapa citada que some ou muda de papel reprova; arquivada vale | `test_cobre_apagado_do_pedido_reprova`, `test_etapa_do_entregar_muda_de_papel_reprova`, `test_arquivada_citada_continua_valendo` | citação | passou |
| A11 `anotar` não perde selo concorrente | `test_anotar_nao_perde_selo_concorrente` | escrita sob trava | passou |
| A12 leitura rasgada e pedido mudado reprovam | `test_escrita_do_pedido_troca_o_arquivo`, `test_pedido_truncado_nao_sela`, `test_pedido_mudou_entre_as_leituras_reprova`, `test_anotar_de_pedido_ausente_recusa` | prefixo do pedido; pedido ausente | passou |
| L1 dois selos em processos paralelos com etapa entre os `gerar` | `test_dois_briefs_em_paralelo_com_etapa_entre_os_gerar` | corrida real (processos) | passou |
| L2 etapa de outro papel completa e sela, hook aceita | `test_etapa_nova_de_outro_papel_completa_e_sela`, `test_completa_so_a_etapa_nova_de_outro_papel` | sha do texto completado | passou |
| L3 re-selar em dia não regrava | `test_reselar_em_dia_nao_regrava` | idempotência | passou |
| L5 hook durante `anotar` não barra | `test_hook_durante_anotar_nao_barra` | 200 leituras, 0 falhas | passou |
| L6 e L7 brief sem o título gerado e `brief` sem `selar` | `test_brief_sem_o_titulo_gerado_continua_reprovando`, `test_brief_sem_selar_so_le_e_reprova` | sem título; só leitura | passou |

## Cenários e resultado real
- CI: `gh pr checks 1581` no head 0ecd1b59: bateria (passos, pareceres, python 3.14, suíte verde, verificações longas), instalação, as 10 partes da suíte, teto de pulados, árvore já provada e as 5 specs de mutação do diff em `pass`. Fora a exceção do brief, `catraca`, `catraca (conferência)` e `bateria (espera parecer)` esperam os pareceres. Suíte não rerrodada (PARECER-LE-O-CI).
- Módulo novo à mão: `python3 -m unittest tests.test_selo_paralelo`: `Ran 31 tests in 17.130s`, `OK`.
- Afetados à mão: `python3 -m unittest tests.test_anotar tests.test_arquivar_historico tests.test_selo_confere_cobre tests.test_selo_repositorio`: `Ran 136 tests in 92.423s`, `OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho 1e30b979… --modulos test_selo_paralelo` saiu rc=2 (`sem veredito`): o `bin/forge-testes` da base não lista o módulo novo e o módulo nem carrega na base (`AttributeError: ... TITULO_DO_FORA`). Não vale como vermelho; refiz à mão numa cópia em `$TMPDIR` com o `bin/forge-check` da base e só o título como constante, para o módulo carregar: `Ran 31 tests`, `FAILED (failures=9, errors=21)`. Os testes que já passam na base são de guarda existente (A7, L7, A10) e só confirmam que ela não afrouxou.
- Mutantes: `bin/forge-mutante --cobertura --base 1e30b979…` lista só linhas `coberta · … declarado, não provado`; nenhuma linha de guarda mudada sem mutante. As cinco specs de `tests/mutantes/v049-selo-paralelo-sem-quebra*.json` rodadas por mim com `--processos 2`: 33 mutantes, todos `morreu`, rc=0, nenhum sobrevivente, nenhum sem veredito (4 com `(erro)` sob o mutante e verde sem ele: contam como mortos pela regra). Mesma saída verde no CI do head (as 5 specs).
- Exploração fora da lista: `completar_fora` com destino `None`, vazio e `forge:qa-engineer`, e com o título no fim do brief sem quebra de linha: completa só o id ausente, sem exceção. O `pedido_travado` trava a pasta e não aninha: só `anotar`, selo, entrega e os dois arquivamentos o usam, nenhum chama outro dentro da trava (sem impasse). Pedido que é link para arquivo é recusado antes (`pedido_para_anotar`, `pedido_do_brief`), então a troca do link por arquivo regular que o `os.replace` faria não é alcançável por esses caminhos.
- Carga: sem PSI no cgroup; `cpu.stat` no início do bloco de mutantes e no fim: `usage_usec 500438158` e `1483961514`, `nr_throttled 401` e `1016`. A primeira tentativa dos mutantes saiu sem veredito por carga alta da máquina (`load1/nproc 1.00`, teto 0.75); repetida com folga, rc=0.

## Riscos e pendências
- O B1 do modelo de ameaças (hash das decisões divergente barrar o acionamento no hook) está fora deste cartão e segue proposto pela segurança.
- Teto de pulados e medida do corpus (`tests/apoio_volta_unica.py`, +0,388% acumulado, dentro do teto de +0,5%) lidos nos checks verdes do CI.
