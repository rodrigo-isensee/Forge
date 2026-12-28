---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-modulo
commit: 763b1580f3438d4c49d8c4cfcfaf6e79562c9531
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052, E900.537 (PR 1915)

Aprovado, sem achados. O módulo novo grava e lê o registro de autoria com as conferências pedidas no modelo de ameaças, e entra sem uso: nenhum hook nem comando o chama.

Gatilhos: controles do Forge (`hooks/`, `tests/catraca.py`), autoria de parecer.

afrouxamento real: não. A lista protegida da catraca só ganha dois itens, nenhuma asserção de teste nem mutante saiu, e o código que os controles usam hoje não mudou.

- ci: 763b1580f3438d4c49d8c4cfcfaf6e79562c9531 verde

## Achados

## Sondas

## Condições do modelo de ameaças
- **C1, cumprida.** Cada nível abaixo da casa é aberto a partir do descritor do anterior, sem seguir link, e tipo, dono e modo são conferidos no que já está aberto (`hooks/_autoria.py:81-106`). Vale para gravar e para ler. Testes: `test_link_em_qualquer_nivel_e_recusado` e `test_link_para_pasta_vazia_nao_recebe_nada`.
- **C2, cumprida.** Os dois módulos estão na lista protegida (`tests/catraca.py:50`), e o teste da catraca cobre cada um (`tests/test_catraca.py:2754`).

## Casos exigidos
Os 13 têm teste. Cada recusa do módulo (link, tipo, dono, modo, espera em FIFO, trava, base, linha ilegível, falta de suporte da plataforma) tem mutante declarado, e os três jobs de mutação estão verdes no CI.

| Caso | Teste em `tests/test_autoria_maquina.py` |
|---|---|
| 1 | `test_grava_e_le_de_volta` |
| 2 | `test_duas_bases_nao_se_misturam`, `test_linha_de_outra_base_no_arquivo_nao_volta` |
| 3 | `test_a_mesma_base_por_outro_caminho_da_o_mesmo_arquivo` |
| 4 | os dois testes citados em C1 |
| 5 | `test_outro_dono_e_recusado`, `test_modo_aberto_ao_grupo_e_recusado`, `test_fifo_ou_pasta_no_lugar_do_arquivo_nao_trava` |
| 6 | `test_o_ambiente_nao_muda_a_leitura` |
| 7 | `test_ler_nao_cria_e_distingue_sem_pasta_de_sem_registro` |
| 8 | `test_linha_ilegivel_nao_derruba_as_outras` |
| 9 | `test_gravacoes_ao_mesmo_tempo_ficam_inteiras`, `test_a_gravacao_espera_a_trava` |
| 10 | `test_trava_por_link_nao_e_seguida` |
| 11 | `test_sem_fcntl_nao_grava_nem_quebra` |
| 12 | `test_hooks_e_validador_que_decidem_o_bloqueio_sao_protegidos`, em `tests/test_catraca.py` |
| 13 | `test_nenhum_outro_arquivo_usa_o_modulo` |

O caso 5 simula o outro dono pela identidade do processo: o teste não cria arquivo de outro usuário.

## O que foi sondado além dos testes
22 sondas, só com casa e pasta fictícias, todas com o resultado esperado. As principais:
- link sem destino em cada um dos quatro níveis e na trava: nada gravado, e o destino não é criado;
- pasta da máquina, pasta da autoria e arquivo com um bit a mais para outros (execução, escrita ou leitura) ou com escrita do grupo: não grava e não lê;
- trava aberta a outros ou trocada por FIFO: não grava e não espera;
- pasta trocada por link depois de aberta: o destino do link continua vazio.

A recomendação A1 do code review (registro anterior sem fim de linha) confere pela leitura do código. Não é achado de segurança: o efeito é um registro a menos, nunca um a mais, e o módulo ainda não tem uso.

## Texto público
Título, descrição, commit, fragmento e comentários do código descrevem só o que o módulo faz. Nenhum segredo no diff, por leitura.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sonda local e os dois arquivos de teste tocados (600 testes, `OK`). Suíte e mutação: as do CI, concluídas e verdes no commit revisado. Lacuna: o `gitleaks` não está nesta máquina.
