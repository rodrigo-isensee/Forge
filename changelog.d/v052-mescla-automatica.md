### Adicionado
- `forge-fechar --laco --disparo`: um comando percorre os PRs abertos para a develop e junta, um por vez, os que têm os três pareceres (review, QA e segurança) publicados e aprovados pela conta dona, todos os checks verdes, sem o rótulo `afrouxa-regra` e sem arquivo do portão. Nasce desligado: só roda com `~/.forge-contrib/mescla-automatica` dizendo `ligada`, e apagar o arquivo desliga, inclusive a junção em espera. Cada junção grava uma linha (hora, PR, head, merge e checks) em `~/.forge-contrib/mescla-automatica.log` (v052 E900.1296)

### Alterado
- `forge-fechar --disparo` ficou mais restrito: exige o botão ligado e os três pareceres publicados (antes o status deles era lido só no head, onde o `publicar` não o grava), aceita uma junção por vez na máquina, não traz a base para a branch (com arquivo em comum, vai à junção manual) e não faz a limpeza (sai com código 3) (v052 E900.1296)
