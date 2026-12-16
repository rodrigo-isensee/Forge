---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-brief-2
commit: a359d842edc67d96eaf8ea17f45f8f31aebf404f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049 (repositório de código do pedido no brief gerar; E1.2454, PR 1550)

- ci: a359d842edc67d96eaf8ea17f45f8f31aebf404f verde

## Escopo lido
Diff `e20d66f6..a359d842`, um commit: `bin/forge-check` (função nova `mesmo_repositorio` em :11799 e 5 linhas no começo do `cmd_brief_gerar`, :12055 a :12059), `bin/forge-testes` (o módulo novo na tupla `FORGE_CHECK`), `tests/test_repo_codigo_brief.py` (8 testes, dois repositórios locais com origin nu, sem rede), `tests/mutantes/v049-repo-codigo-brief-2.json` (6 guardas) e o fragmento `changelog.d/v049-repo-codigo-brief-2.md`. Código: 15 linhas, dentro do teto (H1); um comportamento só (o `proximo` e a `entrega` do PR 1546 ficam para PRs seguintes, como a etapa pede).

## Verificações
- **A linha vira `--codigo-em`.** Sem a opção, `repo_de_codigo` (o `resolver_repo` já existente, sem mecanismo novo) lê a linha do pedido e o caminho segue pelo mesmo `repositorio_do_codigo` de hoje; a opção explícita não muda. O teste confere Base-sha e Revisar-sha do repositório do código e a linha `git -C <código> worktree add`, sem `forge-copia clone` nem `git push`.
- **Recusas.** Caminho que não é git sai com rc 3 e linhas divergentes com rc 2, antes de qualquer Base-sha (falha fechada, nunca o git do controle por suposição); a guarda em `bin/forge-check:12056` tem teste dos dois ramos.
- **Nada muda sem a linha.** Sem a linha, `repo_de_codigo` devolve a própria `raiz`, e `mesmo_repositorio` empata pela igualdade de pasta (:11802) antes do git, o que cobre as fixtures fora do git; a linha que aponta o próprio controle ou uma worktree dele empata pelo `.git` comum (:11805) e não vira `--codigo-em`. O git que falha numa das pastas não empata (teste com duas pastas inexistentes).
- **Mutantes:** check `mutação (specs do diff)` verde no head, com a spec das 6 guardas (`bin/forge-check:11802`, `:11805` nos dois operandos, `:12055`, `:12056`, `:12059`); cada uma com teste de comportamento, nenhum que leia a fonte.
- **Teste do delta:** `python3 -m unittest tests.test_repo_codigo_brief` na minha cópia, no head: 8 testes, OK.
- **Afrouxa regra?** Não: nenhum invariante, regra com ID ou hook tocado; o caminho novo só acrescenta recusa. O rótulo que a catraca pede por tocar `bin/forge-check` é do dono, como o PR diz.
- **PR e commit:** Conventional Commits em português; o corpo cita origem e autoria do PR 1546 e traz critério de reversão; fragmento de changelog sem tocar o `CHANGELOG.md`. A junção espera o PR 1547 (mesmo arquivo), como a etapa manda.

## Parecer
Aprovado. O `brief gerar` passa a tomar a linha `Repositório de código:` do pedido como `--codigo-em`, recusa com rc 3 e rc 2 sem gerar brief e não muda nada sem a linha ou com a linha apontando o próprio repositório. CI do head verde fora dos checks que esperam parecer e rótulo.
