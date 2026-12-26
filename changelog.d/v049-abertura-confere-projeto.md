### Alterado
- A abertura de sessão confere o repositório do projeto antes de preparar a branch `forge/upgrade-<versão>`: o `.git` tem de ser o do próprio projeto e a config dele não pode definir filtro. O projeto que não passa fica sem a branch automática, a abertura segue normal e o motivo vai para o `registro.log`; para atualizar o modelo dele, rode `forge-upgrade` à mão.
