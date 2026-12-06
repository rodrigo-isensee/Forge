### Corrigido
- pre-push: FORGE_SEMAFORO_ESPERA_S que não é inteiro de 1 a 999999 (1.5, espaço, índice com substituição de comando, 20 dígitos, 0, 08, negativo) cai no padrão de 300 s com aviso, sem erro de conta e sem deixar o semáforo da máquina órfão; teste em tests/test_pre_push_semaforo.py e trecho do .githooks/pre-push entregue ao dono (SEMAFORO-ESPERA-NAO-INTEIRA-ORFAO)
