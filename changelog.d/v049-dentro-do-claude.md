### Corrigido
- dentro_do_claude sobe pelos pais a partir de /proc/self (no sandbox com o /proc de outro namespace de pid, a subida pelo getppid não achava o bwrap nem o claude), e a recusa por bwrap (forge atualizar, forge voltar-versao, limpeza do cache no forge doutor) diz a saída do dono num terminal Flatpak; testes sem mock nos pontos de uso (v049 E1.215, I-130, I-153)
