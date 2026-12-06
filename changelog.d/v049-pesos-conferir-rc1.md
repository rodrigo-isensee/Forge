### Corrigido
- pesos do CI (v049 E1.687, PESOS-CONFERIR-RC0-COM-PESOS-ERRADOS): `scripts/pesos-do-ci.py --conferir` lê os tempos medidos no CI e sai 1 quando o peso de uma unidade difere do medido por mais de 2 vezes e 2 s, com uma linha por unidade; antes dava rc 0 com pesos errados por fator 5.
