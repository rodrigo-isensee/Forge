---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-operacao-em-curso
commit: 3ef351a17f3917335544063c127f7f340c3bb66d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1758 (E900.168, parecer da E900.184)

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:76 · Em repositório com refs no formato reftable, o git não grava `CHERRY_PICK_HEAD` nem `REVERT_HEAD` como arquivo: cherry-pick ou revert de um commit só, parado, passa (reproduzido, git 2.53.0). Leia essas duas também com `git rev-parse -q --verify <marca>`.
- A2 (recomendado) bin/forge-enviar-pareceres:11 · A linha da docstring foi a 180 colunas, e as vizinhas quebram perto de 130. Quebre a linha.

## Parecer
Aprovado. O comando faz o que a E900.168 pede: com operação do git parada na raiz, recusa antes de juntar qualquer commit, diz qual é e a deixa como estava. Um comportamento só, dentro do teto de tamanho.

afrouxamento real: não. Comparado com a develop, só entram recusas novas; nenhuma conferência, teste ou regra sai.

### As perguntas do brief
**1. As seis marcas cobrem o que o git deixa no meio do caminho, inclusive em worktree?** Sim, no formato de refs padrão. Em repositórios de brinquedo, na cópia principal e em worktree ligada, a função recusou cherry-pick de um e de dois commits, revert, merge, rebase, `rebase --apply` e `am`, também com o índice já igual ao HEAD. O `--git-path` acha a marca na pasta própria da worktree. Duas observações:
- **bisect:** fica fora da lista e passa. Não é falha: o `cherry-pick --abort` não mexe no estado dele (o `BISECT_LOG` seguiu lá).
- **reftable:** é a lacuna de A1. Não bloqueia: não é o formato padrão do git, e merge, rebase, `am` e a sequência de dois commits são recusados nele também.

**2. A segunda conferência está no lugar certo?** Sim. Ela vem depois de tudo o que fala com a rede e da leitura do índice, na linha anterior ao `try` da junção. A primeira também é necessária: no rebase parado o HEAD está solto, e sem ela a pessoa leria outro motivo. Sobra o intervalo entre a segunda leitura e o início do `cherry-pick`, sem rede no meio, que conferência prévia nenhuma fecha.

**3. O `--abort` só desfaz a junção do próprio comando?** Sim, fora o intervalo do item 2 e o caso de A1. Medido em worktree, com a junção falhando de propósito, com um e com dois commits: o HEAD voltou ao de antes e não sobrou marca. Com arquivo da pessoa mudado e fora do índice, o texto dela ficou intacto; com um commit só, nesse caso, o git nem começa e o `--abort` não tem o que desfazer.

**4. A descrição do PR bate com o diff?** Sim: as seis marcas, as duas conferências, a recusa sem leitura, os sete testes (o da raiz dada de outra pasta no segundo commit), os onze mutantes e os dois commits da reversão. A ressalva de que os mutantes não rodaram no computador do autor segue verdadeira, e a mutação do CI passou.

### Testes
- O módulo `tests.test_pareceres_envio_unico` rodou aqui: 30 testes, OK.
- Cada guarda nova tem teste do ramo de falha e mutante em `tests/mutantes/v052-envio-unico-operacao-em-curso.json`; `forge-mutante --conferir` achou os trechos no lugar.
- A suíte e a mutação foram lidas no CI do head de código, não refeitas aqui.

- ci: 3ef351a17f3917335544063c127f7f340c3bb66d verde
