---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-neutra
commit: 111dd90d8e8e8bbec81abe02da313e11a5b93728
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a leitura da cópia não obedece à config gravada depois da conferência (E900.1254, PR 2026)

## Achados
- A1 (recomendado) bin/forge-check:667 · reproduzido: `git(raiz, "worktree", "add", ...)` roda o `filter.x.smudge` da cópia; sem `worktree` na lista, não roda. Nenhuma chamada atual faz isso, e nada avisa quem fizer. Correção: isentar só o par `worktree list`, com um teste do `add`
- A2 (recomendado) bin/forge-check:654 · reproduzido: `core.attributesFile` da cópia deixou de valer; com `z text eol=lf` nele e CRLF no disco, `diff --name-only HEAD` dá `z`, e a base e o git cru dão vazio. Correção: `attributesfile` na lista de dados do `GIT_FILTRO`, com um caso em `CopiaComum`

## Parecer
**Aprovado.** O defeito descrito está corrigido: o filtro e o driver de merge gravados depois da leitura da config não rodam, e a cópia comum responde como o git sem proteção, menos no caso raro do A2. Nenhum achado bloqueia.

afrouxamento real: não. Nenhuma chamada que existe hoje perde proteção: por `worktree` e `init` só passam a listagem e a criação de pasta, que não rodaram o programa da cópia nas sondas. A asserção trocada continua exata, com um arquivo a mais. O A1 trata de uso futuro, que hoje não existe.

- ci: 111dd90d8e8e8bbec81abe02da313e11a5b93728 verde

Runs 52820024812 e 52820072539: suíte em 10 partes, instalação, mutação das quatro specs do diff e conferência da catraca verdes. `bateria` espera o parecer e `catraca` espera o rótulo.

### O mutante declarado equivalente é mesmo equivalente?
É o último de `tests/mutantes/v048-git-neutro-3.json`, que põe o bloqueio de transporte também nos comandos de rede (`bin/forge-check:703`).

Sim; não é um teste que falta. Na rede, `rede_do_usuario` (`bin/forge_pareceres.py:572`) regrava `GIT_ALLOW_PROTOCOL` e `GIT_NO_LAZY_FETCH` depois do ponto mutado. Quando ela não consegue ler a config, o `git()` devolve 128 sem rodar, com ou sem o mutante.

Comparei o `git()` original e o mutado, com proxy e `protocol.allow` na config da cópia. No `ls-remote` e no `fetch`, o processo final teve os mesmos argumentos e as mesmas variáveis `GIT_*`, e a saída foi igual. Só as leituras anteriores diferem: `git config` e `ls-remote --get-url`, que não abre conexão. O motivo no campo cita apenas leituras de config; a conclusão não muda.

O comportamento segue protegido: com a lista de protocolos em `none` no lugar certo, o mesmo `ls-remote` do teste desse mutante devolve 128.

### O valor esperado em `test_sem_origem_copia_os_de_bin` é legítimo?
Sim. O `git()` passou a carregar o `forge_git.py`, e a cópia usada nos testes precisa dele. O teste segue comparando a lista exata e o conteúdo de cada arquivo, e o mínimo subiu de 2 para 3. O mutante que tira o `forge_git.py` da cópia (`tests/mutantes/v052-leitura-neutra-2.json`) morre nesse teste, no CI.

### `worktree` e `init` na lista
As únicas chamadas são `worktree list` (`bin/forge-check:12204` e `:12471`) e o `init` do `bin/forge-mutante:1356`. Os outros `worktree add` do repositório usam outras funções. A isenção é necessária: a listagem precisa da pasta comum verdadeira, e o `init` roda antes de haver repositório.

Um uso futuro passaria sem aviso, sim: a isenção vale para o subcomando inteiro, e só um comentário a limita à listagem. É o A1. O `init` numa cópia existente não rodou o filtro armado.

### O que mais foi comparado com o git sem proteção
Respostas iguais em: checkout esparso com índice esparso, clone raso, clone parcial sem transporte e objetos por `alternates` relativo.

### O que foi conferido
- `tests/test_leitura_neutra.py`, `tests/test_apoio_copia_forge_check.py` e o teste do comando de rede em `tests/test_git_neutro.py`: 33 testes verdes no head.
- A suíte inteira e a mutação são as do CI; não rodaram aqui.
- Os três formatos recusados foram conferidos pelos testes, não por uso em projeto real.
