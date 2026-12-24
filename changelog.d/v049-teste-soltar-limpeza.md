### Corrigido
- O `tests/test_jarvis_soltar.py` só apaga a pasta temporária depois que todo filho do atalho saiu: o `gh` do `jarvis-forge` fica noutro grupo de processos, escapava do sinal e gravava durante a limpeza (`Errno 39`, que parou uma entrega). Filho que não sai em 30 s reprova o teste. (v049 E1.3621)
