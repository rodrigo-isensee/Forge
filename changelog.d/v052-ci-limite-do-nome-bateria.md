### Corrigido
- O comentário do agregador do ci.yml diz o limite do nome reservado bateria: a proteção só vale no head que contém o commit que a criou (55d2b07f9, v049 E1.2578); o ci.yml de antes dele já aceita workflow_dispatch e chama o agregador de bateria também fora de PR. Só comentário; o comportamento do CI não muda (v052 E900.1632)
