# Bug: o `wait` novo do `fim()` do forge-fechar faz o TERM no grupo de processos estourar o prazo sob carga

- Severidade: alta (o head 5187e992 deixa a `bateria` vermelha; regressão da correção E1.780 volta 1)
- Responsável sugerido: autor da entrega (`bin/forge-fechar`, linha 581)
- Ambiente: head 5187e992, python 3.14 local e CI python 3.12 (parte 1/10)

## Passos
1. Na raiz da cópia, rodar 24 vezes em paralelo `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_fechar_sinal.Teste.test_l5_term_no_grupo_de_processos_tambem_grava_fim_codigo_143`.

## Esperado
24 de 24 passam (na base a9b99433: 24 de 24).

## Obtido
No head 5187e992, 5 de 24 estouram `subprocess.TimeoutExpired` (prazo de 90 s do teste); o CI do PR 1289 falhou igual no mesmo teste (`suíte (python 3.12, parte 1/10)`, run 47832216779). Isolado, passa.

## Evidência
O delta do head é só `wait "$dorme_pid"` em `fim()`. O TERM no grupo mata o sleep e o script; sob carga o `fim` fica preso no `wait`.
