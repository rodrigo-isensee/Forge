---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 41d82c314b2b72520a90c25b46445752a99707b2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, a promoção lê o repositório pelo mesmo git das outras ferramentas (PR 1987, E900.964)

- ci: 41d82c314b2b72520a90c25b46445752a99707b2 verde

Lido: `2f3d3289cb98e86fbebd967fcffc38f9522e83d3..41d82c314b2b72520a90c25b46445752a99707b2`, o diff inteiro, mais o `git()` do `bin/forge-check` e quem chama o script (`bin/forge-fechar`, `hooks/parecer.py`).

## Achados
- A1 (recomendado) scripts/promover-homolog.py:97 · a falha do git perdeu a causa: `git diff` com ref inexistente dizia `bad revision` e agora manda conferir "a rede, a credencial", que não têm relação. Citar a rede só no `fetch` e, nos outros, sugerir rodar o comando citado à mão para ver o erro
- A2 (recomendado) tests/test_promover_homolog.py:1032 · o teste do aviso de descontinuado ficou sem efeito: `git()` devolve sempre stderr vazio, então a afirmação não falha mais. Remover o teste, ou afirmar que nada sai no stderr do processo
- A3 (recomendado) docs/promocao-integrador.md:9 · o guia não cita a recusa da cópia parcial nem que o `git fetch origin` deixou de herdar as `GIT_*` do ambiente fora da configuração injetada (`GIT_CONFIG_COUNT`, `KEY_n`, `VALUE_n`, `PARAMETERS`); `GIT_CONFIG_GLOBAL` também sai

## Parecer
**Aprovado.** A entrega faz o que a etapa pede e nada além. Os três achados são de mensagem, teste e guia, e não devolvem a entrega.

afrouxamento real: não. As leituras seguem sem as variáveis `GIT_*` herdadas e sem substituição de objeto, com o mesmo limite de 120 s; a busca herda menos do ambiente do que antes, e a cópia parcial, que passava, agora para. Nenhuma conferência da promoção saiu. Os dois mutantes retirados não deixam guarda descoberta (abaixo).

### Perguntas do brief
**Sobra chamada de git fora da função comum?** Não. Os `subprocess.run` que restam no script são o `forge-check pr`, a leitura do `gh` e o `gh pr create`. Todo git passa pelo `git()` do script, que só chama o do `bin/forge-check`.

**A falha para a promoção?** Sim, nos quatro casos: código diferente de zero, tempo esgotado, git ausente e `forge-check` ausente; nunca há recuo para outro git. A mensagem traz o comando, o código e o que conferir, sem o texto do git. É suficiente na busca e fraca nas leituras locais (A1). Onde a falha é aceita (`ok_vazio`), quem chama decide como antes.

**A cópia parcial para antes de começar?** Sim: a conferência vem depois de achar a raiz e o manifesto e antes da busca e de qualquer passo, também no `--dry-run` e no `--conferir-ref`. Cada uma das três chaves basta.

**Os dois mutantes retirados estão cobertos?**
| Mutante | O trecho | O que cobre hoje |
|---|---|---|
| a busca usa a configuração do ambiente | deixou de existir no script; a regra vive no `git()` do `bin/forge-check` | `test_fetch_segue_com_a_configuracao_do_ambiente` continua na suíte; numa sonda, tirar essa regra do `forge-check` faz a busca parar com 128 |
| sem o aviso de descontinuado no stderr | deixou de existir: a função comum captura o stderr e não o devolve | o ruído não tem mais por onde sair; o teste antigo passa sempre (A2) |

### Efeitos declarados pelo autor
Os três se confirmam. Precisão no segundo: das `GIT_CONFIG_*`, a busca mantém só as que injetam configuração, listadas no A3.

### O que rodei
- `python3 -m unittest -v tests.test_promover_git_limpo`: 7 testes, OK.
- `--conferir-ref` do head com o script da base e com o novo, na mesma cópia: saída idêntica e código 0 nos dois (sem versão nova, então o caminho da release fica com a suíte do CI).
- Sonda num repositório descartável, base contra head: busca com configuração injetada passa nos dois; busca sem remoto e `diff` com ref inexistente param com 1 nos dois.
- A suíte e a mutação são as do CI, com as quatro specs do diff verdes.
