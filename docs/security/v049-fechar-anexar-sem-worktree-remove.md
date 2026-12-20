---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-anexar-sem-worktree-remove
commit: 4e2b6afd0723e0c8067eccc55023f6887a8b54cf
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3118, PR 1624, forge-fechar sem git worktree)

Gatilhos: R-VERIFY (hook de envio na marca), envio ao origin fora do sandbox (bin/forge-fechar), limpeza por rm -rf.

Resultado: os pontos 1 (rm -rf) e 2 (init que falha) estão corretos. O ponto 3 tem afrouxamento real do R-VERIFY: a cópia nova só leva o `core.hooksPath` escrito literalmente na config local; o hook de envio ativo na cópia de quem roda por `.git/hooks` ou por `include.path` não roda no envio da marca, e rodava com o `git worktree add`, que dividia o diretório comum e a config.

## Achados

- A1 (bloqueante) bin/forge-fechar:2052 · R-VERIFY: a cópia só leva o core.hooksPath literal da config local (--local --get, sem includes); hook em .git/hooks sem hooksPath ou hooksPath por include.path não roda no push da marca (rodava com a worktree). Levar o valor efetivo (S1, S2).

## Sondas

- S1 · sonda.sh caso-githooks githooks (pre-push em .git/hooks, sem core.hooksPath; copia_da_marca do head e git push na cópia) · espera: HOOK-RODOU no push da cópia, como no push do repositório · obtido: HOOK-RODOU só no push do repositório; push da cópia sem hook
- S2 · sonda.sh caso-include include (core.hooksPath vindo de include.path da config local) · espera: HOOK-RODOU no push da cópia · obtido: HOOK-RODOU só no push do repositório; push da cópia sem hook

## Detalhe dos achados

**A1.** Evidência: `bin/forge-fechar:2052-2054` lê `git config --local --get` de `user.name`, `user.email` e `core.hooksPath`. Sem `--includes`, o `--local` não segue `include.path`/`includeIf`; sem a chave, a cópia (repositório novo de `git init`) usa o próprio `.git/hooks`, que só tem os exemplos do modelo. Antes (`git worktree add`), a cópia dividia a config e o `hooks/` do diretório comum, e o hook rodava. O comentário em `bin/forge-fechar:2043-2044` e o fragmento do changelog afirmam que "o hook de envio roda", o que só vale para o caso do `core.hooksPath` literal (o da `scripts/preparar-estacao.sh`, que o teste novo cobre). `bin/forge-init:287-300` sustenta de propósito o caso "hooks ativos em .git/hooks, sem core.hooksPath", então a configuração é das previstas pela fábrica. Caminho: quem roda `forge-fechar --corte` (fora do sandbox) numa cópia com o pre-push ligado por `.git/hooks` ou por include envia `melhoria/marca-<versão>` e faz commit e merge (pre-commit, commit-msg) sem os hooks em vigor; nenhuma mensagem avisa. O alvo do envio é fixo (`HEAD:refs/heads/<ramo da marca>`) e o CI refaz a bateria, então o ganho de um atacante é baixo; o defeito é a guarda local desligada em silêncio, contra o requisito do brief. Severidade: média. Correção mínima (P): ler o valor efetivo com `--includes` (`git config --local --includes --get core.hooksPath`, idem para a identidade) e, sem valor, gravar na cópia `core.hooksPath` = `<diretório comum>/hooks` (o `$comum` já calculado), que é o que a worktree usava; caminho relativo segue como está (resolve na raiz da cópia, como na worktree). Teste: os dois casos de S1 e S2 no `tests/test_fechar_marca_sem_worktree.py`, com o registro do gancho no push. Dono: autor do PR (o dono do `bin/forge-fechar` na etapa E1.3107).

**Ponto 1 (rm -rf), sem achado.** `bin/forge-fechar:2076` e `:2207`: `$tmp` vem de `mktemp -d` (pasta nova, 0700) e a falha do mktemp agora para com `die` (`:2068`, `:2199`), então `rm -rf -- "$tmp/marca"` nunca vira `/marca`. O rm do GNU não segue link: na sonda, um link na raiz da cópia para fora dela e um link em `.git/` para `objects/` do repositório foram apagados sem tocar o alvo (`alvo-ext=vivo`, `objetos-proj=3/3`, `git fsck` limpo). O arquivo `alternates` é texto; apagá-lo não alcança os objetos do repositório de quem roda, e os objetos novos (merge, commit) são gravados na cópia, não no diretório comum.

**Ponto 2 (init que falha), sem achado.** `bin/forge-fechar:2047-2050`: `git init`, a escrita do `alternates`, o `remote add` e o `fetch` estão numa cadeia `&&` dentro de `if ! { ...; }` com `return 1`; o `config` e o `checkout` só correm depois dela, e a falha de cada `config` também retorna. A escrita do `alternates` em `"$1/.git/objects/info/"` falha quando o init não criou `"$1/.git"`, o que fecha também o caso de um `GIT_DIR` herdado. O teste `test_init_que_falha_nao_mexe_no_repositorio` prova com a pasta temporária dentro do projeto (rodado aqui: 5 testes, OK).

**Ponto 3, o que está certo.** O valor literal copiado aponta ao mesmo lugar que a worktree usava (absoluto: o mesmo; relativo: a raiz da cópia, como a raiz da worktree); a cópia não herda filtros, `fsmonitor`, `sshCommand` nem auxiliares de credencial da config local que o agente grava (estreitamento), e a URL vem de `git remote get-url origin`, já reescrita pelo `insteadOf`, igual à que a worktree usaria. Só a falta do valor efetivo (A1) afrouxa.

## Riscos aceitos e ferramentas

Nenhum risco aceito. Suíte: CI do head 4e2b6afd com 26 checks verdes, 5 pulados (os de push na develop) e `bateria (espera parecer)` pendente por este parecer; rodei só o teste novo e as sondas locais (`git` real, sem rede). Ferramentas: `gitleaks`, `zizmor` e `actionlint` não se aplicam ao diff (sem workflow nem segredo); revisão estática e sonda local.
