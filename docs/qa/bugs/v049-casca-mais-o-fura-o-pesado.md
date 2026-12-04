# `bash +o pipefail -c "…"` e `bash +O extglob -c "…"` não contam como pesados

- Severidade: alta (hook de controle: o pesado roda sem a vez)
- Responsável sugerido: autor do PR 1162 (hooks/pesado.py)
- Ambiente: head 2fdbab2c, `python3 -I`, `pesado.pesado(cmd, pesado.PESADOS_DO_FORGE)`
- Passos: `pesado.pesado('bash +o pipefail -c "bin/forge-mutante x.json"', pesado.PESADOS_DO_FORGE)`
- Esperado: True (como `bash -o pipefail -c …`, que o teste cobre)
- Obtido: False (idem `+O extglob`). `OPCOES_COM_ARGUMENTO_DA_CASCA` traz `+o` (hooks/pesado.py:52), mas `texto_do_c` encerra na primeira palavra que não começa com `-` (hooks/pesado.py:336), então `+o` nunca é alcançado.
- Evidência: o bash aceita `+o nome` e `+O nome` antes do `-c`; nenhum teste do PR usa `+o` nem `+O`.
