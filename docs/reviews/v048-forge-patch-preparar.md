---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-patch-preparar
commit: 4a8e57f20cb1a245327bafe4c67955374c2076e3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048, forge-patch preparar, delta da volta 1 (E14.35)

Volta por delta no head 4a8e57f2, cópia própria de revisão. Delta lido por `forge-check parecer delta docs/reviews/v048-forge-patch-preparar.md` (8481ef06..4a8e57f2): no domínio, `bin/forge_patch.py`, `tests/test_forge_patch.py`, `tests/test_hooks.py` e `tests/mutantes/v048-forge-patch-preparar-{2,4,5}.json`. A 1ª rodada (reprovado, A1 a A4) fica no git.

- ci: 4a8e57f20cb1a245327bafe4c67955374c2076e3 verde

## Parecer
**Aprovado.** Os quatro bloqueantes da 1ª rodada estão resolvidos, e as correções pedidas pela segurança e pelo QA que caem no código estão no delta, sem mudança fora do pedido.

- **A1 (fixture com `README.md`):** a fixture usa `notas.txt` em `repo`, `test_arquivo_livre_recusa` e `test_arvore_suja_recusa`. As 5 partes da suíte do CI no 4a8e57f2 passaram, e com elas o `test_reval_delta`.
- **A2 (guarda C-1):** `tests/test_hooks.py:4056` isenta só as linhas que começam com `bin/forge_patch.py:`, com o motivo citando o A4 do parecer de segurança. O prefixo inclui os `:`, então outro arquivo `bin/forge_patch*` não passa. `tests.test_hooks.EscritaPublica` deu 9 OK.
- **A3 e A4 (operandos sem teste do ramo de falha):** refiz S1 e S2 no head, um operando por vez, com `python3 -m unittest tests.test_forge_patch`. S1 (`barrada is None` sozinho) dá 1 falha. Sem `com_controle(nome)`, 4 falhas. Sem a checagem de parte vazia, `.` e `..`, 3 falhas. Com `com_controle(copia)` no lugar de `motivo + copia`, 1 falha. Os mutantes M28 a M31 e M33 declaram as mesmas trocas.
- **Segurança A1 (cópia do mesmo repositório):** `identidade` compara o diretório comum (worktree) ou o `origin` normalizado (clone, sem `/` nem `.git` no fim) com as sessões registradas, que são `raizes()[2:]`. Um `git init` solto sob `wt/` não tem nenhum dos dois em comum e é recusado (M25). Um `origin` vazio não conta como identidade (M26). Na sessão que não é repositório, o diretório comum fica vazio e não casa com a cópia, que já passou por `--show-toplevel`. Um clone com o `origin` igual ao de uma sessão passa, como pedia a correção mínima da segurança. O teste cobre o mesmo `origin` e um `origin` diferente.
- **Segurança A2 e A3:** `~` no começo do nome entra em `CAMINHO_TORTO` (M27). O controle na cópia é recusado pelo `com_controle(motivo + copia)` (M32 tira a cópia e M33 tira o motivo, cada um com teste próprio).
- **QA A3:** o auxiliar `preparar` converte exceção que escapa do `main` em `self.fail`. Assim nenhum mutante morre por erro em vez de asserção.
- **Mutantes (só o delta, `--processos 1`):** os specs 2, 4 e 5 morreram todos: M9 a M16 e M25 a M33. `bin/forge-mutante --cobertura --base 8481ef06` cobre as linhas 62, 72 e 110. `--conferir --base 9479650b` encontrou o trecho de cada spec no lugar. O spec 4 tem 8 mutantes, no limite, e o M33 abriu o spec 5.
- **Tamanho (H1):** `git diff --numstat 9479650b..4a8e57f2 -- bin/` dá 8 + 142 = 150 linhas de código, no teto e não acima dele. Para caber, as docstrings viraram comentário na linha do `def`. O conteúdo é o mesmo e a leitura não piora.
- **Commit:** um só, `fix(patch): ...` em Conventional Commits, com a etapa citada.
- **Fora do delta:** os cartões da 1ª rodada da segurança continuam com ela. Não abri cartão novo.
