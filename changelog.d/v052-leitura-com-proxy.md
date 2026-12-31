### Corrigido
- A leitura do `origin` nos pareceres volta a responder quando a rede sai por um proxy configurado no ambiente do git (`GIT_CONFIG_COUNT` ou `git -c`): passam só `http.proxy` e `http.proxyAuthMethod` (gerais ou de um endereço). Endereço, ref, credencial e programa do ambiente seguem ignorados, e o `origin` que não responde segue recusando.
