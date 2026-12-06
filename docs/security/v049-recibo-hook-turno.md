---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-hook-turno
commit: 96e22ae20ed719c8c1d27c7187a939e4f2c89f94
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 E1.665 (PR 1219, revalidação no delta até 96e22ae2)

## Gatilhos
Gatilhos: controle do Forge (hooks/recibo.py, arquivo travado, hook Stop), analisador de entrada (o transcrito).

## Verificação
- ci: 96e22ae20ed719c8c1d27c7187a939e4f2c89f94 verde
Runs do head `96e22ae2`: CI 47586863378, Catraca 47586863393 e Obsoletas 47586863391, todos em `success`. O head do PR (`5db48f86`) só acrescenta os pareceres de review e de QA, e o CI dele (47588701349) também está verde, menos o check `bateria`, que espera este parecer. Nesta máquina rodou só `LC_ALL=C.UTF-8 python3 -m unittest tests.test_hook_recibo`: 53 OK. Nenhum mutante rodou aqui.

## Resumo
Volta por delta. Lido: `forge-check parecer delta` de `6db7d7bd..5db48f86`. No domínio só entra `hooks/recibo.py`, com o trecho do dono 83c02eb0. Fora do domínio, conferidos só para fechar o A1: `tests/test_hook_recibo.py` (S1 a S3), as duas specs de mutantes e o fragmento do changelog. A rodada anterior está no git (parecer reprovado em `6db7d7bd`).

O trecho do dono faz o que a correção mínima do A1 pedia. `de_conversa` (hooks/recibo.py:55-59) aceita como conversa só `assistant`, `user` e `attachment` com `queued_command`. A fronteira do turno (hooks/recibo.py:100-102) aplica `fecha_fala` só a pares consecutivos desses registros. `queue-operation`, `system` e `attachment` de hook deixam de fechar a fala. O delta só estreita o conjunto de fronteiras: nenhum registro que antes não fechava passou a fechar. `isinstance(anexo, dict)` protege contra anexo malformado, e `rodada` já descarta registro que não é objeto.

Estado dos achados anteriores:
- A1 (bloqueante): fechado em 83c02eb0. As sondas viraram testes: S1 em `test_s1_seg_queue_operation_depois_da_fala_final_nao_esconde_o_agente_sem_recibo` (volta), S2 em `test_s2_seg_system_entre_o_recibo_e_o_agente_nao_parte_o_recibo` (cala) e S3 em `test_s3_seg_system_entre_o_texto_e_o_contador_nao_larga_o_agente_de_antes` (volta), todos passando. O mutante M7 (filtro trocado por `if True`) aponta para os três. M5 e M6 guardam os dois ramos de `de_conversa`, e M28 foi repontado para a linha nova.

O delta de testes e specs não reabre nada. A `isenta` retirada de `tests/mutantes/v048-recibo-contador-hook-4.json` era a condição do antigo `abre_turno`, que não existe mais no código. Retirá-la não afrouxa. O rótulo afrouxa-regra do `hooks/` é do dono e não pesa neste parecer. Nenhum defeito novo no delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, o teste afetado e o CI do head, tudo local e passivo. Continua aberta a lacuna da rodada anterior: não deu para medir aqui a ordem em que os registros assíncronos são gravados em relação ao Stop. Com a correção, essa ordem não muda mais o veredito do hook.
