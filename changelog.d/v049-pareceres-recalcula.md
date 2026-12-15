### Corrigido
- o check bateria (pareceres) recalcula quando um parecer é publicado no PR: o novo fluxo pareceres.yml reage ao status parecer-* verde e reexecuta só o job de pareceres do último run de CI do head, sem rerun manual (v049 E1.2258)
