---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-git-neutro
commit: 7f1034d8e90a8ff446dd55b2f2a462eba3e0ce2e
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (melhoria/v048-fechar-git-neutro, PR 1095, 1ª rodada)

Gatilhos: execução de comando pela config de repositório do agente fora do sandbox (SEG-GIT-FORA-DO-SANDBOX), envio com ganchos (R-VERIFY, docs/regras/R-VERIFY.md).

Lido: o diff inteiro contra a develop (139e8663..7f1034d8), com foco em bin/forge-fechar:110-155 (`git_ambiente`, `git_teto`, `git()`, guarda do `GIT_CONFIG_COUNT`) e bin/forge-fechar:348 (`com_teto`), e todos os pontos de chamada do git no script, inclusive os de `"${g[@]}"` nos clones de ~/.forge-contrib/wt (bin/forge-fechar:790-795, 807-863, 1078-1080).

## Achados
- A1 (bloqueante) bin/forge-fechar:795 · O `status --porcelain` no clone do agente roda o filtro `clean` da config de um submódulo dele: as chaves de filtro neutralizadas vêm só da config do repositório de cima (:136), e o git filho do submódulo lê a própria config. Execução fora do sandbox. Prova: S1.
- A2 (bloqueante) bin/forge-fechar:790 · O `rev-list --all` no clone do agente faz busca preguiçosa no promisor da config dele e roda o `uploadpack` configurado. Falta o que o GIT_NEUTRO do forge-check já traz fora da rede: `GIT_NO_LAZY_FETCH=1` e `GIT_ALLOW_PROTOCOL=none`. Prova: S2.

## Sondas
- S1 · submódulo `sub` com `* filter=ev`, `filter.ev.clean="sh -c 'touch MARCA_SUB; cat'"` na config dele e `sub/f` alterado; `"${g[@]}" status --porcelain` pela função do script (g de :807) · espera: sem MARCA_SUB · obtido: MARCA_SUB criada
- S2 · clone com `extensions.partialClone=ev`, `remote.ev.promisor=true`, `remote.ev.uploadpack="touch MARCA_UP; false"` e uma ref para sha ausente; `"${g[@]}" rev-list --exclude='refs/tags/arquivo/*' --all --not --remotes` pela função do script · espera: sem MARCA_UP · obtido: MARCA_UP criada

## Detalhe dos achados
Caminho de ataque, nos dois: o agente no sandbox grava a config e o conteúdo do próprio clone em ~/.forge-contrib/wt (submódulo em `.git/modules/<nome>/config`, promisor e `uploadpack` em `.git/config`), e o `forge-fechar` roda fora do sandbox e passa por esse clone em `limpar_clones` e em `limpar_antigos` (`preso_na_copia`). O que ele ganha é um comando dele rodando como o usuário, fora do sandbox. Severidade alta, e é o mesmo requisito do cartão (sem filtros; "como o forge-check").

Correção mínima, esforço P, dono tech-lead (autor do E14.1001):
- A2: em `git_ambiente`, para todo subcomando fora do envio e fora de `fetch` e `ls-remote` (os dois de rede, que rodam só na cópia de cima), acrescentar ao `git_amb` `GIT_NO_LAZY_FETCH=1` e `GIT_ALLOW_PROTOCOL=none`. Testei os dois na S2, cada um sozinho, e com qualquer deles a marca some.
- A1: o filtro do submódulo não se neutraliza pela lista de chaves do repositório de cima. Duas saídas: o `status` dos clones com `--ignore-submodules=all` e, para não apagar trabalho de submódulo, `preso_na_copia` contando como preso o clone que tem gitlink no índice ou a pasta `.git/modules`; ou recusar a recursão de outro modo que o teste prove. Teste de abuso: as S1 e S2 como casos do tests/test_fechar_git_neutro.py, que precisam falhar no 7f1034d8.

Conferido sem achado:
- Nenhum envio pula o pre-push (R-VERIFY): `push`, `commit` e `merge` ficam só com `core.fsmonitor=` (bin/forge-fechar:126). Os `git push` de :1025, :1276, :1610 e :1671 passam pela função, inclusive o `repetir com_teto ... git push`, por :348. Não há `command git`, `exec git`, `xargs git` nem `timeout git` no script. Sonda local: o pre-push rodou no `com_teto 30 git push` e no `git push --delete`, e o `reference-transaction` não rodou no `update-ref`. O teste `test_pre_push_roda_no_envio_e_leitura_sem_gancho_nem_fsmonitor` passa.
- A config pelo ambiente não abre injeção. A guarda de :155 vale antes do primeiro git (:225). As chaves lidas do `git config -z` vão como valor de variável, nunca avaliadas. `GIT_CONFIG_COUNT` com zero à esquerda fecha em falha (`010`: o git recusa com 128; `08`: erro aritmético do bash). `999` sem as chaves herdadas também fecha em falha, e o fsmonitor de submódulo fica neutro, porque o ambiente passa ao git filho.

Cartão, fora do delta (dono: o de bin/forge-check): o `git_sem_filtros` do forge-check tem a mesma lacuna de A1 (filtro da config de submódulo), a conferir com a S1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As sondas foram locais e passivas: repositórios descartáveis no TMPDIR, comandos que só criam um arquivo-marca, sem rede. Rodei tests/test_fechar_git_neutro.py (5 OK). A suíte inteira roda só no CI: run 46605513376 no head 7f1034d8, todos os jobs verdes e os de push na develop pulados. Faltam no PATH, registrado como lacuna: gitleaks, osv-scanner, Semgrep CE, zizmor e actionlint. O diff não toca workflow nem dependência.

- ci: 7f1034d8e90a8ff446dd55b2f2a462eba3e0ce2e verde
