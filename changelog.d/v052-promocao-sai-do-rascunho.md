### Corrigido
- No clone do Forge, o agente tira do rascunho e junta o PR `promocao/<versão>` para a homolog quando a conferência da promoção passa sobre o commit da branch, no lugar de procurar parecer com o nome dela; só esses dois comandos ganham prazo próprio no hook (40 s; vencido ou com leitura que falha, recusa).
