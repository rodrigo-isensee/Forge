### Alterado
- O semáforo e o hook pesado leem as medidas do container (cgroup v2: cpu.stat, memory.max e memory.current, folga de 3 GB livres no total) no lugar da carga do servidor; sem cgroup v2 legível, caem no /proc com aviso (E1.272)
