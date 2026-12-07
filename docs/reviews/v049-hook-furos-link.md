---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-furos-link
commit: 1b75dc9b18426a23c20758ebbfd310b3b4b93606
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (PR 1278, hook-furos-link)

Etapa E1.874. Diff `6783ca1b..1b75dc9b`: o trecho do dono em `hooks/conformidade.py` (46db08e0, `REF_DO_GIT`, `ref_do_git` e o `fisico` na origem do rev-parse), o teste do ataque (56187058) e a correção E1.849 (373cbab7, 1b75dc9b).

- ci: 1b75dc9b18426a23c20758ebbfd310b3b4b93606 verde

O CI do head é o run 47883938018, `success`: as 10 partes da suíte, a instalação, as verificações longas e a `catraca (conferência)` estão verdes. Pendente, só a `bateria (espera parecer)`.

## Achados
- A1 (recomendado) tests/hooks/conformidade/gitcomum-v3-fora-do-git-libera.json:19 · Com a fixture passada a `ln -s`, nenhum teste exercita o link físico com o cwd fora do git (`topo` nulo no `ref_do_git`); a recusa existe (sonda abaixo), mas falta a fixture `-barra` com `ln` físico fora do git que a prenda.
- A2 (recomendado) tests/mutantes/v048-git-objetos-vazios-2.json:32 · A guarda realinhada (hooks/conformidade.py:2446, curinga que expande para objeto do .git) cita teste que não existe desde 8c6d0685; o forge-mutante dá controle vermelho. Já na develop, não vem deste PR; mesma falta na guarda da linha 22.

## Parecer
**Aprovado no head 1b75dc9b.**

Trocar as três fixtures `gitcomum-v3-*-libera` para `ln -s` não esconde furo. O que elas guardavam (origem do rev-parse que só alcança a regra genérica `.git/` segue livre) continua valendo para o link simbólico, que o #512 libera de propósito porque o hook resolve o nome na escrita seguinte. O lado físico passou a ser recusado, e o `tests/test_hook_conformidade_furos.py` cobre isso na raiz, na worktree, por curinga e por variável. A fixture de fora do git, que o Controlador apontou, não é defeito do trecho. Com o cwd fora de qualquer cópia, o `git rev-parse` real falha e o link não chega ao `.git` da raiz. O hook mesmo assim recusa, pela falha fechada que já trata o `-C` de outro repositório como o `.git` da raiz. É um falso positivo conservador e coerente com o desenho, não uma liberação. Falta só o teste que o prenda (A1).

Sondas que rodei no hook do head, num repositório temporário (rc do hook):
- `ln "$(git rev-parse --git-dir)"/HEA? h` e `.../HEAD h` com o cwd fora do git: 2 (recusa); `ln -s` igual: 0.
- `ln --symbolic .../HEAD h`: 2 (opção longa não se libera, falha fechada); `ln -sfn`: 0; `cp -al`: 2.
- `.../worktrees/../refs/heads/<branch>`: 2 (o nome resolvido casa `REF_DO_GIT`); `.../logs/HEAD`: 0 (não move a branch).

A isenta de `tests/mutantes/v049-hook-furos-link.json` se sustenta. A linha da base (2406) não foi apagada, só ganhou o argumento `fisico`. O `forge-mutante --cobertura --base 6783ca1b` a casa como `isenta`, e a linha nova (2413) sai `coberta` pela guarda que tira o `fisico` da chamada e pelas duas guardas realinhadas das specs v046.

Mutantes que rodei com 1 processo no head: todas as 7 guardas de `tests/mutantes/v049-hook-furos-link.json` morreram (linhas 2412, 2413, 2418, 2419, 2438, 2446). As guardas realinhadas de `tests/mutantes/v046-conformidade-caminho-git-4.json` (2413) e `-5.json` (2413, 2446) também morreram. A de `v048-git-objetos-vazios-2.json` deu controle vermelho, e a causa vem de antes deste PR (A2).

Testes que o diff toca, rodados um por vez: `test_hook_conformidade_furos` (5 OK) e `test_hook_git_comum` (fixtures `gitcomum-*`, OK). A medida do corpus (`tests/apoio_volta_unica.py`) confere: 7170397 + 1626 = 7172023 = 7172483 − 460, +0,023% sobre a develop e +0,306% sobre 7150166, dentro da alçada de +0,5%. O teste dela passou no CI do head.

O tamanho fica dentro do H1 (cerca de 20 linhas de código em `hooks/conformidade.py` e 1 em `bin/forge-testes`). O `test_hook_conformidade_furos` entrou em `RODAM_OS_HOOKS`, os commits são coerentes e o fragmento está em `changelog.d/`.
