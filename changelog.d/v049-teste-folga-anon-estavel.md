### Corrigido
- tests/test_folga_anon_kernel: a sonda S5 lê um /proc forjado (FORGE_PROC, MemAvailable de 3 GiB) e não o MemAvailable real, que oscilava entre as duas leituras e derrubava o CI em PRs alheios; a prova de que medir() não passa do MemAvailable fica (v049 E1.1419).
