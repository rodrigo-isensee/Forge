### Corrigido
- O salvamento da pasta de controle, o decisor e o reuso da suíte em paralelo leem o git pelo mesmo caminho protegido do `forge-check`. Submódulo de pasta não vazia, que eles deixam de abrir, vira recusa no salvamento, e na suíte impede o reuso do resultado verde (v049 E1.3678).
- A suíte em paralelo reprova, com o motivo, quando não consegue ler o estado da árvore de trabalho (v049 E1.3678).
