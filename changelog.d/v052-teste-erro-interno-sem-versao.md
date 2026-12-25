### Corrigido
- Teste do erro interno de outra classe na rodada do hook pesado: a falha é provocada por um pid que não cabe no sistema (OverflowError), sem depender do limite de recursão do leitor de JSON, que varia com a máquina e deixou a rodada diária vermelha (E900.163)
