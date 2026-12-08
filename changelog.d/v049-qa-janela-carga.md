### Adicionado
- Skill qa-testing: o parecer de velocidade ou de E2E registra a janela de carga (início e fim, pelo `cpu.pressure` do cgroup ou, sem PSI no kernel, pelo `cpu.stat`; não pelo /proc/loadavg); sem ela, sai inconclusivo (v049 E1.984).
