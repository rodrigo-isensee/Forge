# Envio de parecer: um passo por chamada

Receita dos portões (review, QA, segurança, devops) para gravar e enviar o parecer sem recusa falsa dos hooks nem volta pela neutralidade: Write ou Edit, uma ação por chamada, `git pull --rebase origin <branch>` e nenhum ID curto de mutante. É receita, não regra: a validade do parecer, presa ao domínio, segue no `R-REVIEW`. O Jarvis avisa dela no brief que manda escrever parecer; os agentes de portão a citam pelo caminho.

A pasta do portão: `docs/reviews/` (review), `docs/qa/` (QA), `docs/security/` (segurança), `docs/devops/` (devops).

1. **Escreva o parecer pelo Write ou pelo Edit**, nunca por `cat`, `echo` ou heredoc no Bash, a partir do `_modelo.md` da pasta do portão (no Forge, em `templates/projeto/`); `forge-check docs` valida o frontmatter. Achado até 300 caracteres; regra se cita pelo ID, não copiada.
2. **Publique antes de commitar** (ADR 0019, CA3): com o `commit:` igual ao head do PR aberto da branch, ou ancestral dele com só commits de parecer depois (o parecer de outro portão, commitado antes; sem merge nem aceite), grave pelo Write o mesmo texto em `.forge/pareceres/<pedido>/<tipo>.md` (`<tipo>` é o `tipo:` do frontmatter: `review`, `qa`, `revisao-seguranca` ou `revisao-devops`), nunca por `cp`, que a M9.1 recusa, e em chamada própria, separada de qualquer outro Write (com 2 Write em lote, se um falha, a autoria da cópia não fica registrada e o `publicar` recusa), e rode `forge-check parecer publicar .forge/pareceres/<pedido>/<tipo>.md`, o do plugin, pelo nome (nunca o `bin/` da cópia). Recusado, não commite: relate a recusa. A autoria vem da cópia gravada pelo Write na pasta de pareceres: vale na cópia da sessão, numa worktree dela, no clone de `forge-copia clone` da área liberada com o `origin` da sessão e na worktree desse clone; o `publicar` pede um PR aberto da branch, e sem ele recusa.
3. **Uma ação por chamada do Bash**, com o caminho e a branch literais:
   - `git add docs/<pasta do portão>/<pedido>.md` (o seu caminho, explícito; nada de `git add .` nem `-A`);
   - `git commit -m "docs(<portão>): parecer de <pedido>" -m "<linhas de atribuição>"` (vários `-m`, sem heredoc; `<portão>` é `review`, `qa`, `seguranca` ou `devops`);
   - `git push origin <branch>`.
   Na chamada de ação crítica (commit, push, pull), nada de heredoc, `$?`, `$VAR`, `${...}` nem `&&` encadeando outra ação: os hooks leem o comando inteiro e recusam o que não sabem resolver.
4. **Envio recusado por estar atrás do remoto:** numa chamada, `git pull --rebase origin <branch>`; noutra, o `git push origin <branch>` de novo. As cópias de trabalho não têm upstream: sem `origin <branch>`, o pull falha.
5. **Sem ID curto de mutante no parecer.** Cite o mutante pela guarda (`<arquivo>:<linha>` e o que ela barra) ou pelo arquivo de `tests/mutantes/`; o ID curto do JSON, solto no texto, cai na neutralidade (`R-NEUTRO`) e devolve o parecer.
6. **Sem forma de chave no texto.** Exemplo com prefixo de chave de serviço (token de forja, chave de acesso de nuvem, cabeçalho de chave privada) reprova o passo Segredo do CI (`scripts/verificar-contribuicao.sh`) e devolve o parecer: descreva a chave pela classe, sem escrevê-la.
