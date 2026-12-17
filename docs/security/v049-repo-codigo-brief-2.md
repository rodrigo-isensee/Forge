---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-brief-2
commit: a359d842edc67d96eaf8ea17f45f8f31aebf404f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-repo-codigo-brief-2 (E1.2456, PR 1550)

Diff `e20d66f6..a359d842`: `mesmo_repositorio` novo e o ramo sem `--codigo-em` do `cmd_brief_gerar` em `bin/forge-check`, uma entrada em `bin/forge-testes`, o teste `tests/test_repo_codigo_brief.py`, a spec de mutantes e o fragmento do changelog. Sem workflow, dependência nem segredo.

## Gatilhos
Gatilhos: controle do Forge (o `forge-check brief gerar` passa a ler um caminho do pedido e a rodar git nele).

## Ataques
Pergunta da etapa: o caminho lido da linha `Repositório de código:` do pedido abre leitura ou escrita fora do repositório de código declarado? **Não.**
- **Caminho até o git:** a linha passa pelo `resolver_repo` já existente (`bin/forge-check:4988-5006`, revisado no E1.2372/E1.2380): absoluto ou `~`, linhas divergentes rc 2, byte nulo e pasta que não é git rc 3, devolvendo o topo pelo git. Depois vai pelo mesmo `repositorio_do_codigo` do `--codigo-em` (`bin/forge-check:11808-11821`, chamado em `:12060-12064`): realpath, conjunto de caracteres de shell, igualdade com o topo e recusa do `.git` comum do controle. Nenhum filtro antigo foi afrouxado; o PR só acrescenta a fonte.
- **`mesmo_repositorio` (`bin/forge-check:11799-11805`):** só decide entre "nada muda" e seguir para a validação. Falha do git numa das pastas não empata (vai à validação, falha fechada); empatar só desliga o `codigo_em`, o que volta ao comportamento sem a linha (clone e envio no próprio controle), nunca abre outro repositório.
- **Leitura:** com `codigo_em`, o `montar_brief` lê só o repositório validado (`base_sha_real` e `sha_a_revisar` em `bin/forge-check:11890-11899`), pelo `git()` com `GIT_NEUTRO` (fsmonitor e hooks zerados) e filtros zerados. **Escrita:** o `brief gerar` grava só no controle (`gravar_brief`, `arquivar_etapas_fechadas`); no repositório do código, nada. A `worktree add` sai como texto do brief, com o caminho já restrito a `[A-Za-z0-9/._-]`.
- **Sondas (todas no head, fixture de dois repositórios do próprio teste):** caminho com `;` e espaço no nome de um repositório válido: rc 1, recusa pelo conjunto de caracteres, sem linha de worktree. Subpasta do repositório do código: o brief usa o topo do repositório declarado. Atalho simbólico para o controle: sem `worktree add`, brief de clone como antes. `/etc`: rc 3. Repositório do código com `core.fsmonitor`, `core.pager`, `core.sshCommand`, `diff.external`, `core.alternateRefsCommand`, `core.hooksPath` e filtro `clean`/`smudge` hostis apontando um script que cria uma marca: o `brief gerar` sai rc 0 e a marca não aparece.

Rodei `tests.test_repo_codigo_brief` no head: 8 testes OK. Fora do meu domínio (vai ao `tech-lead`, não é achado): a recusa do caminho vindo da linha do pedido cita `--codigo-em:` na mensagem, embora a opção não tenha sido usada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais com git; nenhuma varredura de dependência aplica (sem dependência nova). Suíte: CI do a359d842 verde (suíte 1-10, bateria, instalação, mutação das specs do diff, teto de pulados, árvore já provada); `bateria (espera parecer)` e `catraca (espera rótulo)` esperam o parecer e o rótulo.
- ci: a359d842edc67d96eaf8ea17f45f8f31aebf404f verde
