### Corrigido
- A trava interna da fila pesada tem prazo: presa por outro processo além do prazo da fila, a tarefa pesada é recusada com o motivo e o caminho da trava, em vez de prender o hook até ele ser encerrado e o comando rodar sem a vez; ao soltar a vez, em que não há o que recusar, o hook avisa e registra em 7 s; os outros hooks não mudam (v052 E900.1364)
