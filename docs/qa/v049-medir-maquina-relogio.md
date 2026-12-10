---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-medir-maquina-relogio
commit: 162c698c6528f25a0a69034bede746ae1f3bf793
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-medir-maquina-relogio (PR 1261, E1.620)

- ci: 162c698c6528f25a0a69034bede746ae1f3bf793 verde

## Achados
- A1 (recomendado) tests/mutantes/v048-medir-quedas.json:117 · a isenção "agora - info.st_mtime < INTERVALO_S" é redundante: o trecho segue dentro da linha nova e o M1 da v048 já foi realinhado; o motivo é válido, mas a isenção pode sair depois do merge

## Critério → teste → resultado
Fonte: pedido v049 E1.578 (cartão MEDIR-MAQUINA-RELOGIO-E-DUPLA-ANOTACAO, ideias I-291 e I-293); não há CA-n, a obrigação são as duas ideias.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| I-293: data do arquivo no futuro não para a anotação | test_i293_data_no_futuro_nao_para_a_anotacao_e_o_intervalo_volta_a_valer | mtime no futuro (+2 dias); intervalo de 5 min volta a valer | passou |
| I-291: duas chamadas paralelas anotam uma linha | test_i291_duas_chamadas_paralelas_depois_do_intervalo_anotam_uma_linha_so | duas chamadas presas juntas após a guarda (barreira) | passou |
| Regressão do hook (arquivo novo, teto, intervalo) | test_hook_medir_maquina (14 testes) | arquivo vazio, acima do teto, dentro do intervalo | passou |

## Vermelho antes do verde
Comando: bin/forge-testes --vermelho a93df986b874b89e908acb9dd5b4b801764e1e32 --modulos test_hook_medir_maquina_relogio (rc=0):

    vermelho: base=a93df986b874 head=162c698c6528 módulos=test_hook_medir_maquina_relogio (restrito por --modulos)
    revertidos à base: bin/forge-testes, changelog.d/v049-medir-maquina-relogio.md, hooks/medir-maquina.py
    ...test_i291_... · H=ok · B=falha · prova (asserção)
    ...test_i293_... · H=ok · B=falha · prova (asserção)
    contagem: prova (asserção)=2

Os dois testes caem na base (hook sem o conserto) e passam no head.

## Mutantes (spec tests/mutantes/v049-medir-maquina-relogio.json)
Não rodei mutação local (o brief a manda ao CI). Conferi a spec contra o diff, uma guarda por linha:
- M1 (sem o 0 <=, data futura) cai em test_i293; M2 (except OSError com pass no lugar de return, trava) cai em test_i291; M3 (sem o st_size and, arquivo novo) cai em test_anota_hora_boot...; M4 (corte depois da anotação) cai em test_acima_do_teto...
- Cada linha de guarda mudada (flock, st_size and 0 <=, st_size > TETO_BYTES) tem mutante; os campos de dois mutantes conferidos no hook por grep (1 ocorrência cada). Os checks bateria (verificações longas) e catraca (conferência) do head estão verdes.

## Isenção da guarda movida
tests/mutantes/v048-medir-quedas.json isenta o trecho "agora - info.st_mtime < INTERVALO_S". Motivo válido: a guarda do intervalo foi movida para dentro da trava e lida pelo fstat; o M1 da v048 foi realinhado ao trecho novo (ainda mata test_dentro_do_intervalo...) e a linha nova tem M1 e M3 desta spec. Não afrouxa; ver A1.

## Trecho do dono
hooks/medir-maquina.py traz o trecho do dono 3b47d160 (DECISÃO DO DONO de 19:25 confirma a autoria). Lido sem edição. Observação sem gravidade: o aparar troca o inode por os.replace e a trava fica no inode velho; só afeta chamadas durante o corte (raro, a linha já foi escrita).

## Testes afetados rodados (um por vez)
- python3 -m unittest tests.test_hook_medir_maquina_relogio: 2 testes, OK.
- python3 -m unittest tests.test_hook_medir_maquina: 14 testes, OK.
- Suíte completa: no CI do head (check-runs verdes; só "bateria (espera parecer)" pendente, que espera este parecer).

## Cenários e resultado real
Caminho feliz, intervalo, arquivo novo, teto, data futura e concorrência cobertos acima. Sem interface; acessibilidade não se aplica.
