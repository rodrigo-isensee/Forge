### Corrigido
- forge-copia: a chave cuja âncora ficou sem modelo volta a promover no `deps --selar`, na mesma rodada, quando a espera guarda a mesma árvore da âncora (o mtime não conta); antes, ficava presa até a espera vencer. A âncora que difere ou não se lê recusa a espera e fica no lugar, e a antiga só sai quando a nova entra. O `--seco` diz o mesmo sem mudar nada (E1.3550, E1.3743)
