### Corrigido
- Testes do `brief gerar --branch` herméticos: o PqDeMerge e o `ConferirBrief` conferem a base com um remoto do próprio teste (`tests/remoto_local.py`), e não com o origin real, que anda durante o CI (v049 E1.3263).
