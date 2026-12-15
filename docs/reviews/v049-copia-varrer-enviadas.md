---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-enviadas
commit: 402189ce22ee6ee30854aabcd9bf05e28d8f9d83
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, forge-copia varrer --enviadas (PR #1500, COPIA-LEVE-DISCO C10; revalidação E1.2339)

Revisor: nova instância do tech-lead (a do review anterior, aprovado em `35ba288b`, não pôde ser retomada), sem ser a autora, em cópia própria (`forge-copia clone --revisao`). Revalidação só no delta da volta E1.2331 (`402189ce`), pelo `forge-check parecer delta docs/reviews/v049-copia-varrer-enviadas.md`: intervalo `ae59b7f1..4b5b78e4`, sem o que veio da base; no domínio, `bin/forge-copia`, `changelog.d/v049-copia-varrer-enviadas.md`, `tests/mutantes/v049-copia-varrer-enviadas-{2,3,6}.json` e `tests/test_forge_copia_varrer.py`. O merge da develop `e82a802e` entra só como base.

## Achados
- A1 (recomendado) bin/forge-copia:991 · Mantido da 1.ª rodada, fora do delta: a ajuda do --enviadas diz "solta também", mas o critério troca o fim do item; a cópia de item mesclado por squash com ramo apagado sai no --apagar e fica no --apagar --enviadas. Alinhar o texto; o C10b decide se soma os dois critérios.

## Parecer
**Aprovado.** A volta fecha o A1 e a sonda S1 da segurança (`c4fbe56c`): no clone, o `enviada()` troca `--branches` por `--exclude=refs/remotes/* --all`, e commit guardado só por tag local, nota ou outra ref própria (stash incluso) segura a cópia.

- **Critério (bin/forge-copia:527):** o `--exclude` vale para o `--all` seguinte, então entram todas as refs locais menos as remotas (a ref remota velha segue sem contar, E1.2177); a worktree segue sem as refs do principal. O reflog do HEAD continua. Mudança de 1 linha de código, mais o texto da ajuda (62-65) e a docstring.
- **Efeito nas cópias reais:** as tags que o clone traz do origin não seguram cópia à toa. Prova na minha cópia: `git rev-list --ignore-missing --exclude='refs/remotes/*' --all --not <ls-remote --heads>` deu 0 commits com as 93 tags do origin presentes. Se um dia houver tag fora de ramo vivo, a cópia fica: o erro vai para o lado seguro.
- **Teste novo** `test_commit_so_em_tag_ou_nota_local_fica`: commit solto preso só por tag leve e, no outro clone, pela nota (o commit de notas fica fora do ramo vivo), com o ramo remoto apagado depois do fetch (a ref remota velha fica). Rodei no `402189ce` com o ambiente limpo, junto dos testes das guardas realinhadas (reflog, ramo do clone, ramo da worktree): `Ran 3 tests in 4.032s`, `OK`.
- **Mutante da troca** (`tests/mutantes/v049-copia-varrer-enviadas-6.json`, guarda da linha 527, volta a `--branches`): o `forge-mutante` recusou pelo semáforo da máquina (load1/nproc 1.00, teto 0.75); apliquei a troca à mão (`de` com 1 ocorrência), rodei o teste dele e voltei o arquivo: `AssertionError: "sairia 'c-tag': enviada: limpa, ..." != "fica 'c-tag': commit fora dos ramos vivos ..."`, `FAILED (failures=1)`: mutante morto. No CI, os jobs `mutação (specs do diff)` de `-2`, `-3` e `-6` estão verdes.
- **Âncoras realinhadas** (`-2.json` e `-3.json`): trocam só o `de` e o `para` para a linha nova, mantendo o sentido (forçar o ramo da worktree, tirar o reflog, forçar o ramo do clone).
- **Changelog:** o fragmento descreve o critério novo; sem outro arquivo editado.
- Commit: um `fix(copia)` em português, mensagem com o motivo e a origem (A1 e S1 do `c4fbe56`).

- ci: 402189ce22ee6ee30854aabcd9bf05e28d8f9d83 verde
Run CI 49555298403 no `402189ce`: 28 jobs success, 5 skipped (os de push na develop e a cobertura informativa); no head `4b5b78e4`, `gh pr checks 1500` todo pass.
