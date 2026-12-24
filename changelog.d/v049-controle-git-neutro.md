### Corrigido
- O salvamento da pasta de controle responde `nada` quando a pasta está igual ao último commit, sem criar commit vazio nem sair com erro (v049 E1.3704).
- O salvamento da pasta de controle, o decisor e o reuso da suíte em paralelo leem o git por uma função só, a mesma do `forge-check`. Submódulo de pasta não vazia, que eles deixam de abrir, vira recusa no salvamento, e na suíte impede o reuso do resultado verde (v049 E1.3678).
- A suíte em paralelo reprova, com o motivo, quando não consegue ler o estado da árvore de trabalho (v049 E1.3678).
