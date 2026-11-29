### Corrigido
- Segurança: o git() único do forge-check, que os hooks rodam fora do sandbox na pasta do -C do agente, roda sempre com core.fsmonitor=false, core.hooksPath=/dev/null e os filtros (clean, smudge, process) da config zerados pelo nome; um repositório com fsmonitor ou filtro não executa mais nada no computador do dono (v048 E14.184, SEG-GIT-NEUTRO-UNICO)
