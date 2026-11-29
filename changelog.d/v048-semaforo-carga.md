### Alterado
- hooks/pesado.py: a admissão do hook pesado passa a usar livre() (carga por núcleo e memória, com o piso_memoria_gb do projeto) no lugar das vagas fixas, com 15 s entre admissões; o teto de 240 s não muda, e o `forge-status --maquina` mostra as tarefas pesadas sem o total de vagas [afrouxa-regra: R-TETO] (O7-SEMAFORO-PESADO PR2, E14.233)
