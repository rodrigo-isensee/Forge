---
tipo: qa
contrato: 1
pedido: release-0.50.4
branch: melhoria/v050-retro-le-pedido-grande
commit: 6ce873bc39f62d35e8cab43bc9b4804f193b3ef2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: release-0.50.4 E3.6, PR 1634 (teto do registro do pedido a 2 MB até 10/01/2027)

Diff testado: `bin/forge_erros.py` (`teto_do_pedido()`, `TETO_AMPLIADO`, `FIM_DO_AMPLIADO`; o aviso passou a 90% do teto do dia), `tests/test_forge_erros.py`, 5 specs de mutante, fragmento de changelog. Nenhum outro uso de `AVISO_DO_TETO` de `forge_erros` no repositório (o de `hooks/ordens.py` é outro).

- ci: 6ce873bc39f62d35e8cab43bc9b4804f193b3ef2 verde

`gh pr checks 1634` no head: suíte partes 1 a 10, teto de pulados, passos, python 3.14, verificações longas, instalação, mutação (lista e as 5 specs do diff, incluso `v050-retro-le-pedido-grande.json`), árvore já provada e catraca (conferência) verdes; pendente só `bateria (espera parecer)`, que espera os pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 2 MB em 21/12, 2 MB em 10/01 23:59, 1 MB em 11/01 00:00 | `TetoAmpliado.test_teto_pelas_datas` | dia do vencimento inclusivo, virada de meia-noite | passa |
| v049 de 1,02 MB lido no prazo (sem motivo, sem aviso) | `test_v049_de_1_02_mb_e_lido_no_prazo` | acima de 1 MB, abaixo de 1,8 MB | passa |
| v049 de 1,02 MB recusado depois do prazo | `test_em_11_de_janeiro_o_v049_volta_a_ser_recusado` | 11/01 00:00 | passa |
| 2 MB lidos, 2 MB + 1 recusado, aviso a 90% do teto do dia | `test_limite_de_2_mb_e_o_aviso_a_90_por_cento` | 1.800.000 sem aviso, 2.000.000 avisa, 2.000.001 recusa | passa |
| teto da retro não muda | `test_teto_da_retro_nao_muda` | retro a 1 MB + 1 | passa |
| arquivado segue o teto do pedido | `PedidosArquivados` (2 testes, agora por `teto_do_pedido()`) | teto e teto + 1 | passa |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_forge_erros`: `vermelho: base=e21105d013b7 head=6ce873bc39f6 módulos=test_forge_erros (restrito por --modulos)`, rc=0; `contagem: não prova (passa na base)=69; prova (API ausente)=4; prova (asserção)=2`. Provam: `test_teto_pelas_datas` (API ausente), `test_v049_de_1_02_mb_e_lido_no_prazo` e `test_limite_de_2_mb_e_o_aviso_a_90_por_cento` (asserção). `test_em_11_de_janeiro...` e `test_teto_da_retro_nao_muda` passam na base por desenho (guardam o que deve permanecer: 1 MB depois do prazo, retro intacta); as trocas de data e de comparação derrubam o primeiro.

## Mutação
`bin/forge-mutante` recusou: "máquina acima do teto: load1/nproc 1.00 no teto 0.75" (3 tentativas, uma após 90 s); nada executado. À mão, em cópia em `$TMPDIR`, com as 5 trocas da spec e `python3 -m unittest tests.test_forge_erros`: data 11/01: 7 falhas; teto 1 MB: 3; inverte `<=`: 9; troca por `<`: 2; `ler_bytes` sem o teto do dia: 3: os 5 morreram. O check do CI "mutação (specs do diff) (v050-retro-le-pedido-grande.json)" passou no head com a ferramenta. `--cobertura --base e21105d0`: linhas 68 (`teto_do_pedido`) e 88 (`ler_bytes(arq, teto)`) cobertas por mutantes declarados; a 92 (aviso) tem mutantes dos specs v049.

## Troca de valor esperado em `LinhaDoPrMain`
`tests/test_forge_erros.py:483`: o literal `1000000` virou `fe.teto_do_pedido()`. Conferido: é a mensagem do mesmo caminho (`pedido p2.md: ilegível ... acima de N bytes`), e N acompanha o relógio (hoje 2000000, no dia 11 1000000); o literal antigo falharia hoje. O valor literal de cada lado do prazo fica garantido por `TetoAmpliado` (`acima de 1000000 bytes` e `acima de 2000000 bytes`). A troca é legítima e não enfraquece a cobertura da mensagem. O relógio fixo de `AvisoDeTamanho.setUp` é restaurado pelo `tearDown` da `Base` (linha 44): não vaza.

## Janela de carga
`cpu.pressure` não existe; `cpu.stat` no início: `nr_throttled 25276`, `throttled_usec 7908967089`. À mão rodou só o afetado (`tests.test_forge_erros`: 75 testes, OK; vermelho em 20 s). A suíte é a do CI.
