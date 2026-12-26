### Corrigido
- No clone do Forge, o agente tira do rascunho o PR `promocao/<versão>` para a homolog quando a conferência da promoção passa sobre o commit da branch, no lugar de procurar parecer com o nome dela; só esse comando ganha prazo próprio no hook (40 s; vencido ou com leitura que falha, recusa). O `promover-homolog.py` lê as refs pelo nome inteiro e sem substituição de objeto.
