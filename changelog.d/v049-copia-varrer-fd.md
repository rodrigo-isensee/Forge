### Corrigido
- forge-copia varrer --apagar move a cópia só pelo fd da pasta das cópias e pelo do .lixo (abertos sem seguir link): a pasta trocada por link no meio não leva pasta de fora para o .lixo nem para a área gravável, o git só confere no .lixo o caminho que dá no inode movido e a pasta que não abre recusa (sai 2) com a cópia no lugar (v049 E1.976, A1 da segurança da release-0.49.3)
