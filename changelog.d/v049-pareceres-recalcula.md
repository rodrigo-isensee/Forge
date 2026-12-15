### Corrigido
- o check bateria (pareceres) recalcula quando um parecer é publicado no PR: o novo fluxo pareceres.yml reage ao status parecer-* verde, acha o PR aberto pelo commit do status (que pode ser ancestral do head) e reexecuta só o job de pareceres do último run de CI do head do PR, sem rerun manual; com o run ainda em andamento, deixa um aviso no log (v049 E1.2258, E1.2290)
