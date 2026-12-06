### Corrigido
- bin/forge-mutante --log grava a rodada no log de prova $TMPDIR/forge-mutantes-<branch>.log (head=, branch=, a saída com o só os ids: do --ids e o base= do --base, e rc=), um por item: o log de outra branch com o mesmo nome, o link simbólico e o HEAD sem branch recusam antes de rodar, e a prova de outro item não aparece (v049 E1.688, MUTANTE-LOG-SOBRESCRITO-ENTRE-AGENTES).
