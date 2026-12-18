### Corrigido
- jarvis-forge passa sozinho o GH_TOKEN do login do gh só ao claude dentro do tmux (sem argv, sem ambiente do tmux), com aviso se a conta tem Admin
- jarvis-forge avisa, sem o valor, quando descarta um GH_TOKEN do ambiente, pausa 3 s depois dos avisos com terminal, confere o repo antes do gh api, e ajuda e README dizem que o token do terminal é descartado
