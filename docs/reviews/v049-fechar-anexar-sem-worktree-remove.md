---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-anexar-sem-worktree-remove
commit: 4e2b6afd0723e0c8067eccc55023f6887a8b54cf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3116, PR 1624, E1.3107: marca do corte numa cópia sem worktree)

Primeira rodada, sobre o diff `81c7175c..4e2b6afd` (2 commits, 7 arquivos): `bin/forge-fechar`, o fragmento `changelog.d/v049-fechar-anexar-sem-worktree-remove.md`, o teste novo `tests/test_fechar_marca_sem_worktree.py`, as specs novas `tests/mutantes/v049-fechar-marca-sem-worktree.json` e `-2.json` e as specs realinhadas `tests/mutantes/v0481-corte-completo-2.json` e `tests/mutantes/v0480-d4-corte-contador-4.json`.

## Achados
- A1 (recomendado) tests/mutantes/v049-fechar-marca-sem-worktree-2.json:9 · a troca do rm da cópia da marca repete a da spec v0480-d4-corte-contador-4.json:79, e a do anexar (v049-fechar-marca-sem-worktree.json:79) repete a de v0481-corte-completo-2.json:79: mesmo de/para e mesmo teste; tire as duas cópias e economize dois mutantes no CI.

## Parecer
Aprovado. O item faz o que o E1.3107 pede, sem mais nada: o `--corte` grava e anexa a marca sem `git worktree`, e a limpeza é o rm da pasta temporária.

Pontos que o brief mandou conferir:

- **Mesmo resultado na branch que o worktree antigo.** `copia_da_marca` (`bin/forge-fechar:2045`) monta um repositório novo com os objetos deste por alternates (caminho absoluto pelo `pwd -P` do `--git-common-dir`; alternates encadeados da base de objetos seguem valendo), as refs `origin/*` deste pelo fetch local e o mesmo `url` do origin, e faz o checkout da mesma ref de antes (`origin/develop` no V5, `origin/<ramo>` no anexar). O merge, o `forge-changelog release` e o commit correm sobre a mesma árvore. Identidade: `user.name` e `user.email` locais vão para a cópia; a global vale para as duas. O teste `test_marca_gravada_sem_worktree_e_a_copia_some` confere a versão no `plugin.json` da marca, o pai igual à `origin/develop`, o autor vindo só da config local e o HEAD de quem roda intacto. Diferença aceita e declarada no PR: outras chaves locais (assinatura de commit, `pushurl`, `insteadOf`) não vão para a cópia. A `forge-copia clone` não grava nenhuma delas (a config local desta cópia tem só as chaves de core, gc e maintenance), então hoje não há gatilho. O push da marca deixa de atualizar a `refs/remotes/origin/<ramo>` de quem roda, mas o anexar busca o ramo antes de usá-lo (`bin/forge-fechar:2062`), então o efeito é nenhum.
- **R-VERIFY: o hook de envio segue rodando no push da marca.** O `core.hooksPath` local é lido com `--local`, que ignora o `/dev/null` que o caminho neutro (`git_ambiente`, `bin/forge-fechar:156`) injeta por `GIT_CONFIG_*`, e é gravado na cópia. Valor relativo (`.githooks`) resolve na raiz da cópia, que é o checkout da develop, como resolvia na worktree. O `push` e o `commit` ficam no caminho de envio, com os ganchos ativos. O teste registra `gancho refs/heads/<marca>` no envio. Nenhum `--no-verify`.
- **O rm -rf só alcança a pasta temporária.** As linhas 2076 e 2207 apagam `"$tmp/marca"`, com `--` e aspas. O `$tmp` vem de `mktemp -d`, que agora para com `die` se falhar (linhas 2068 e 2199), e assim o `$tmp` vazio não vira `/marca`. O rm não segue os alternates, que são só um arquivo de texto dentro da cópia. O `init` que falha para antes do `config` e do `checkout` (o `return 1` do bloco `if ! { ...; }`). Sem isso, eles cairiam no repositório que contém a pasta, o que `test_init_que_falha_nao_mexe_no_repositorio` prova com a pasta temporária dentro do projeto.
- **Specs realinhadas com a mesma guarda.** Em `v0481-corte-completo-2.json`, a guarda do anexar que falha (`if false && ! {` sobre a cópia) é a mesma de antes e muda só o nome da chamada. A remoção da cópia do anexar (`:` no lugar do rm) também é a mesma. Em `v0480-d4-corte-contador-4.json`, a remoção da cópia da marca vai igual. Nas duas remoções, `:` equivale ao `true` de antes. Os testes dessas guardas passam aos novos, porque os antigos (`tests/test_fechar_corte.py:146` e `:409`) contavam o `git worktree list`, que agora fica com uma linha mesmo com o mutante. Os novos medem a pasta que sobra, e o CI matou os quatro arquivos de spec do diff. Os asserts antigos seguem verdes e ainda dizem algo: nenhuma worktree registrada.

**Há afrouxamento real?** Não. Nenhuma guarda sai, e as specs mudam só o trecho e o teste que mata o mutante. O hook de envio segue ativo. A cópia leva menos config local que a worktree, o que estreita o que a config gravável da cópia alcança no envio, sem afrouxar nada. Sem rótulo `afrouxa-regra`, e a catraca do head passou.

Outros itens do checklist:
- Tamanho (H1): cerca de 30 linhas de código de produção, um comportamento.
- Guardas do diff: cada linha de guarda nova (o `if ! { ...; }`, o `return 1`, o `if valor=` e o `|| return 1` do config, os dois `|| die` do `mktemp` e os dois rm) tem mutante declarado nas specs novas e teste do ramo de falha (init, config, sem pasta temporária, sobra da cópia). O `git` falso recusa `git worktree` como o sandbox, e o subprocesso herda o ambiente do `test_fechar_corte`.
- Regras "ferramenta" do `docs/engineering/praticas.md`: suíte, catraca, mutação, instalação e neutralidade vêm do CI do head, abaixo. Nas regras "leitura" que alcançam o diff (nomes, comentário de contrato, regras com ID), não achei desvio. O comentário da função explica o porquê do `--local`.
- Afetados rodados à mão: `python3 -m unittest tests.test_fechar_marca_sem_worktree tests.test_fechar_corte`, 39 testes, OK, e `shellcheck bin/forge-fechar` rc=0. Pela ordem do dono, não rodei a mutação local: vale a do CI no mesmo sha.
- Commits: dois, Conventional Commits em português, com a etapa citada. Fragmento em `changelog.d/`, sem tocar no `CHANGELOG.md`.

- ci: 4e2b6afd0723e0c8067eccc55023f6887a8b54cf verde
Run 50651480445: suíte 10/10, catraca e catraca (conferência), mutação das quatro specs do diff, instalação, bateria (passos, verificações longas, python 3.14) e árvore já provada verdes; só "bateria (espera parecer)" pendente, que espera os pareceres.
