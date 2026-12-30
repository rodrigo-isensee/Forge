---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 7496a1b5136733bf59333a550b63216899c08152
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a promoção lê o repositório pelo mesmo git das outras ferramentas (PR 1987, E900.982, volta 1)

- ci: 7496a1b5136733bf59333a550b63216899c08152 verde

## Achados
- A1 (recomendado) docs/promocao-integrador.md:9 · segue em parte do A3 da rodada anterior: o guia agora cita a cópia parcial, mas não que o `git fetch origin` deixou de herdar as `GIT_*` do ambiente fora da configuração injetada

## Parecer
**Aprovado.** O delta resolve o A1 e o A2 da rodada anterior, traz a recusa que a segurança pediu e não acrescenta defeito. O achado acima não era desta volta e não devolve a entrega.

afrouxamento real: não. A promoção passa a recusar um caso que aceitava, e nenhuma recusa, conferência ou código de saída saiu. O teste do stderr, que passava sempre, agora falha se o ruído do git voltar. O mutante da conferência da cópia parcial só acompanha o nome novo da função.

## Revalidação (E900.982)
Delta lido: de `41d82c314b2b72520a90c25b46445752a99707b2` a `7496a1b5136733bf59333a550b63216899c08152`, pelo `forge-check parecer delta`.

- **A recusa de `remotes.origin`.** Vem antes da busca e de qualquer passo, nos três modos, na mesma leitura da config que já recusava a cópia parcial. Vale para a config da cópia, a incluída e a da árvore de trabalho (teste do item). Em sonda, vale também com maiúsculas, valor em duas linhas, um membro só e valor vazio; grupo com outro nome não para a promoção. O comando que a mensagem sugere mostra o arquivo e o valor.
- **O alcance.** A conferência lê os arquivos de config, como a docstring diz. Configuração injetada pelo ambiente de quem roda não é da cópia e fica fora desta recusa.
- **As mensagens (A1 anterior).** Só a busca manda conferir rede e credencial; a leitura local manda rodar o comando para ver o erro. Cada ramo tem teste e mutante.
- **O teste que não falhava nunca (A2 anterior).** Agora roda o script e olha o stderr do processo. O mutante que deixa passar o stderr do git está declarado, e a spec dele está verde no CI.
- **O guia do integrador.** A frase nova diz só o que o script faz: para antes de qualquer passo nos dois casos, e a mensagem diz como corrigir. O fragmento do changelog diz o mesmo.
- **O nome da função.** `recusar_config_da_copia` cobre as duas recusas; não sobra citação do nome antigo.

## O que rodei
- `tests.test_promover_git_limpo` (9 testes) e o teste do stderr do `tests.test_promover_homolog`: 10 testes, OK.
- Sonda em repositório descartável, com `gh` falso e remoto local: as formas da chave e os três modos citados acima, código 1, stdout vazio e nenhum programa da cópia rodado.
- A suíte e a mutação são as do CI, com as cinco specs do diff verdes.
