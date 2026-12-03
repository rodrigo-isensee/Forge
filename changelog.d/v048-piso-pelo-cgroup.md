### Corrigido
- O piso de memória livre e a contagem de núcleos do hook agentes e da suite-paralela leem o limite do container (cgroup v2: memory.max, memory.current, cpu.max), com /proc/meminfo e o nó como reserva (E14.1478, CONTAINER-CAI).
